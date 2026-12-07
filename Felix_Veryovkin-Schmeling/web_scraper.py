import urllib.parse
import time
import re


#all the rich. imports are just so the terminal output looks pretty with colors and things
from rich.console import Console
from rich.panel import Panel


#playwright headless browser and beautiful soup html parser imports
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

#both googlesearch and ddgs are depracted, as they were web search engines that were replaced by the direct-to-url


console = Console()

class WebScraper:

    #CSS selector dict for each 'trustworth' website, this is used in the scraping/crawling function further down in the class, basically just a list of html end points that refernce
    # to links that come up from in-site searching

    site_specific_CSS_selectors = {
        "chem.libretexts.org":["a.mt-sortable-listing-link",
                                "a.go-search-link",
                                ".mt-search-results a[href]",
                                ".mt-listing-detailed-title a"],
        "name-reaction.com":["ul li a[href^='/']",
                                "#content a[href^='/']",
                                "main a[href]"],
        "organicchemistrydata.org":[".gsc-webResult .gs-title a.gs-title",
                                    ".gsc-webResult a.gs-title",
                                    ".gsc-results a[data-ctorig]",
                                    ".search-results a[href]",
                                    "main a[href]"],
        "masterorganicchemistry.com":["article h2 a",
                                    "h2.entry-title a",
                                    ".entry-title a"],
        "stenutz.eu":["table a[href]",
                        "main a[href]",
                        "body a[href]"],
        "dlmf.nist.gov":[".ltx_search_results a.ltx_ref",
                            ".ltx_page_content a.ltx_ref",
                            "main a[href]"],
        "mathworld.wolfram.com":["#searchresults a[href$='.html']",
                                "a[href$='.html']"],
        "math.libretexts.org":["a.mt-sortable-listing-link",
                                "a.go-search-link",
                                ".mt-search-results a[href]",
                                ".mt-listing-detailed-title a"],
        "en.wikipedia.org":[".mw-search-result-heading a"],
    }

    #html tags that point to thinks other than content (e.g. carts, signup pages, etc...), this tuple holds them so that the extraction/scraping/crwaling functionality can just skip them whenever it sees on of thses tags
    ignored_htmls_tags = (
        "/special:", #project lulu is **special** :L
        "/search",
        "search.php", #php? what a reference, who is still using php in 2026, archaic ahh language
        "/login", #no logins, project lulu is a ghost
        "/signup", #signing up for things is how they steal and sell your data
        "/register", #why would you register for something??
        "/account",
        "/contact",
        "/about",
        "/privacy", 
        "/terms", #the nemisis of project lulu, we operate in the grey area of TOS
        "/help",
        "/category:",
        "/tag/",
        "/author/",
        "/wp-login",
        "/cart",
        "/donate",
        "action=edit",
        "mail:to",
        "javascript:" #BOOOOOO!!! JS sucksssss :P
    )


    def __init__(self, api_key=None):
        self.api_key = api_key

    #function name is self-explanatory, just takes mathjax (the JS math language) and converts it to LaTeX (the best programming language btw) so the local LLM can understand scraped math content better
    def mathjax_to_latex(self, soup):

        if not soup:
            return soup

        for math_script in soup.find_all('script', type=re.compile(r'math/tex')):
            if math_script.string:
                latex_code = math_script.string.strip()
                latex_node = soup.new_string(f"$${latex_code}$$")
                math_script.replace_with(latex_node)

        for annotation in soup.find_all('annotation', encoding=re.compile(r'(?i)application/x-tex')):
            if annotation.text:
                latex_code = annotation.text.strip()
                parent = (annotation.find_parent('mjx-container') or annotation.find_parent('math') or annotation.find_parent('span', class_='MathJax'))
                latex_node = soup.new_string(f"$${latex_code}$$")
                if parent:
                    parent.replace_with(latex_node)
                else:
                    annotation.replace_with(latex_node)

        return soup

    #deprecated html_cleaning function that was used in the search_refinedment file but that file got superceded by the updated direct-to-url search function,
    # html_to_text function will remain in the codebase incase it finds future use
    def html_to_text(self, html_content, url):
        if not html_content:
            return ""

        original_soup = BeautifulSoup(html_content, 'html.parser')

        #removed html tags from text
        for junk in original_soup(["script", "style", "nav", "header", "footer", "form", "noscript", "iframe", "aside"]):
            junk.decompose()

        filtered_soup = self.mathjax_to_latex(original_soup)

        #finding the containers for the desired content
        body =(filtered_soup.find(class_='mt-content-container') or
               filtered_soup.find('main') or
               filtered_soup.find('article') or
               filtered_soup.find(id='main-content') or
               filtered_soup.find(id='mw-content-text'))

        target_node = body if body else filtered_soup

        #image filter that finds images on the webpage and replaces them with their 'alt text' in the scraped result
        for img in target_node.find_all('img',alt = True):
            ocr_payload = img.get('data-ocr-text', '')
            if ocr_payload:
                img.replace_with(f"Image text: {ocr_payload}")
            else:
                img.replace_with(f" {img['alt']}")
        extracted_text = target_node.get_text(separator=' ', strip=True)

        end_page_markers = ["References","See also", "Subject classifications", "Explore with Wolfram|Alpha", "Citations"]
        for marker in end_page_markers:
            if marker in extracted_text:
                extracted_text = extracted_text.split(marker)[0].strip()



        return extracted_text


    #simple matching function that checks if a string contains a given keyword, used in search logic to determine direct search urls based on
    # user query and keyword lists
    def keyword_match_filter(self, keyword, text):
        pattern = r'\b' + re.escape(keyword) + r'\b'
        return bool(re.search(pattern, text))

    #function that just waits for JS elements to render after visiting a webpage
    def js_loader(self, page, url, timeout=20000):
        page.goto(url, wait_until="domcontentloaded", timeout=timeout)
        try:
            #waits for a page to report no more network transmission, ensuring the page is loaded
            page.wait_for_load_state("networkidle", timeout=6000)
        except Exception:
            #page timeout (happes when a website is down usually, or a new JS bug has been discovered that forces everyone to update their websites)
            page.wait_for_timeout(1000)

    #simple function that checks whether or not the url that gets passed to the scraper is a search endpoint page or something else
    def is_search(self, current_url):
        url_lower = current_url.lower()

        search_indicators = (
            "special:search",
            "/search/",
            "/search?",
            "search.php",
            "?s=",
            "?q=",
            "?query=",
            "&query=",
            "?value="
        )

        return any(indicator in url_lower for indicator in search_indicators)


    #search function that just filters and goes to the search endpoints
    def search(self, query):
        timer_start = time.time()
        query_search = query.lower()
        web_query = urllib.parse.quote_plus(query)

        #sources_search_urls is the current master-list of all direct-search urls
        sources_search_urls = [f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                                f"https://www.name-reaction.com/{web_query}",
                                f"https://organicchemistrydata.org/search/?q={web_query}",
                                f"https://www.masterorganicchemistry.com/?s={web_query}",
                                f"https://stenutz.eu/chem/search.php?n={web_query}",
                                f"https://dlmf.nist.gov/search/search?q={web_query}",
                                f"https://mathworld.wolfram.com/search/?query={web_query}",
                                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                                f"https://en.wikipedia.org/w/index.php?search={web_query}&title=Special:Search&ns0=1"]



        abstract_algebra_and_number_theory_keywords = ["calculate", "formula", "ring", "field", "ideal", "module", "radical", "commutator",
                                                        "solvable group", "abelian", "modulo", "prime", "cryptography",
                                                        "diophantine", "totient", "coprime", "congruence"]

        linear_algebra_and_vector_calculus_keywords =["calculate", "formula", "linear", "variable", "coefficient", "slope", "intercept", "matrix",
                                                        "matrices", "determinant", "vector", "scalar", "eigenvalue", "eigenvector",
                                                        "transpose", "inverse", "dot product", "cross product", "tensor", "basis",
                                                        "dimension", "subspace", "transformation", "gram-schmidt",
                                                        "singular value decomposition", "svd", "qr decomposition", "lu decomposition",
                                                        "hermitian"]

        calculus_and_real_analysis_keywords = ["calculate", "formula", "calculus", "derivative", "integral", "limit", "continuity", "differentiate",
                                                "integrate", "chain rule", "product rule", "quotient rule", "taylor series",
                                                "maclaurin", "differential", "converge", "diverge", "inflection", "concavity",
                                                "maxima", "minima", "l'hopital", "lebesgue", "measure theory", "sequence",
                                                "series", "bernoulli", "infinity"]

        diff_eq_and_math_based_physics_keywords = ["calculate", "formula", "asymptote", "gradient", "hessian", "jacobian", "banach", "hilbert",
                                                    "fourier", "laplace", "sturm-liouville", "wronskian", "bifurcation",
                                                    "attractor", "lipschitz", "sobolev", "dirichlet", "neumann", "cauchy-riemann",
                                                    "residue theorem", "contour integration", "greens function", "partial differential"]

        geometry_and_topology_keywords = ["calculate", "formula", "geometry", "trigonometry", "sine", "cosine", "tangent", "secant",
                                            "cosecant", "cotangent", "angle", "radian", "degree", "triangle",
                                            "circle", "polygon", "sphere", "cylinder", "cone", "volume", "area",
                                            "perimeter", "hypotenuse", "pythagorean", "theorem", "orthogonal",
                                            "parallel", "perpendicular", "radius", "diameter", "circumference"]

        advanced_topology_and_differential_geometry_keywords = ["calculate", "formula", "vertex", "edge", "face", "pi", "homeomorphism", "manifold", "diffeomorphism",
                                                        "homology", "cohomology", "homotopy", "simplicial", "metric space", "hausdorff",
                                                        "compactness", "riemannian", "curvature", "geodesic", "orbifold", "knot theory",
                                                        "affine", "hyperbolic", "parabolic", "elliptic", "topology"]

        statistics_and_probability_keywords = ["calculate", "formula", "statistics", "probability", "mean", "median", "mode", "variance",
                                                "standard deviation", "distribution", "normal distribution", "binomial",
                                                "poisson", "regression", "correlation", "hypothesis", "anova", "chi-square",
                                                "t-test", "p-value", "outlier", "percentile", "quartile", "stochastic",
                                                "percentage"]

        combinatronics_keywords = ["calculate", "formula", "fractal", "mandelbrot", "combinatorics", "combination",
                                                "markov chain", "bayesian", "clt", "central limit theorem", "combinatorial",
                                                "pigeonhole principle", "generating function", "ramsey theory", "graph theory",
                                                "node", "directed graph", "set theory", "union", "intersection", "subset",
                                                "real analysis", "complex analysis", "axiom", "imaginary number", "quaternion",
                                                "boolean", "logic", "proof", "factorial", "bijection", "injection", "surjection",
                                                "poset", "cardinality", "ordinal", "permutation", "unitary", "symmetric", "skew-symmetric",
                                                "lemma", "corollary"]

        general_math_keywords = ["math", "mathematics", "arithmetic", "computation", "algebra", "equation", "function", "proof", "symmetry",
                                 "fraction", "decimal", "ratio", "proportion", "percentage", "absolute value",
                                 "polynomial", "quadratic", "factorization", "logarithm", "exponent", "root", "inequality", "domain", "range",]

        physical_chem_and_quantum_mechanics_keywords = ["quantum", "photon", "spectrum", "absorption", "emission", "spin",
                                                        "configuration", "schrodinger", "hamiltonian", "wavefunction", "hartree-fock",
                                                        "density functional theory", "dft", "hund's rule", "pauli exclusion",
                                                        "heisenberg", "born-oppenheimer", "term symbol", "zeeman effect",
                                                        "effective nuclear charge", "lanthanide contraction", "partition function",
                                                        "hermitian"]

        thermodynamics_and_kinetics_keywords = ["enthalpy", "entropy", "thermodynamics", "kinetics", "equilibrium",
                                        "catalyst", "activation energy", "half-life", "clausius-clapeyron",
                                        "gibbs-duhem", "van 't hoff", "arrhenius", "eyring equation", "fugacity",
                                        "activity coefficient", "exothermic", "endothermic", "pressure",
                                        "temperature", "gas"]

        inorganic_chemistry_keywords = ["ligand", "chelation", "denticity", "organometallic", "crystal field theory",
                                "ligand field theory", "jahn-teller", "backbonding", "hapticity", "metathesis",
                                "zeolites", "spin-crossover", "coordination sphere", "d-d transition",
                                "nephelauxetic", "pi-backbonding", "cisplatin", "ferrocene", "halogen",
                                "noble gas", "alkali", "alkaline"]

        electrochemistry_keywords = ["overpotential", "voltammetry", "impedance", "coulometry", "chemisorption",
                                        "physisorption", "oxidation", "reduction", "redox", "acid", "base", "ph",
                                        "titration", "buffer"]

        general_organic_chemistry_keywords = ["organic", "alkane", "alkene", "alkyne", "alcohol", "ether", "aldehyde",
                                                "ketone", "carboxylic", "ester", "amine", "amide", "aromatic", "benzene",
                                                "polymer", "monomer", "functional group", "bond", "covalent", "ionic",
                                                "metallic", "hydrogen bond", "dipole", "van der waals", "amino acid", "saccharide",
                                                "peptide", "peptide chain", "protein", "monosaccharide", "polysaccharide","carbohydrate",
                                                "lipid", "enzyme", "dna", "rna", "nucleotide", "allosteric", "micelle", "liposome",
                                                "glycolysis", "krebs cycle", "oxidative phosphorylation", "denaturation", "chaperone",
                                                "transcription", "translation", "ribosomal"]

        sterochemistry_keywords = ["london dispersion", "lewis structure", "vsepr", "hybridization", "isomer",
                                    "stereoisomer", "enantiomer", "diastereomer", "chirality", "resonance",
                                    "allotrope", "tautomerism", "carbocation", "carbanion", "carbene",
                                    "nitrene", "epimer", "anomer", "meso compound", "atropisomer", "geometry",
                                    "lattice"]

        reaction_keywords = ["pericyclic", "diels-alder", "aldol", "claisen", "grignard", "sn1", "sn2",
                                "e1", "e2", "snar", "epoxidation", "ozonolysis", "hydrogenation",
                                "retrosynthesis", "syn-addition", "anti-elimination", "regioselectivity",
                                "stereospecificity", "diastereoselective", "nucleophilic", "electrophilic", "product",
                                "mechanism", "reaction", "reactant"]

        lab_methods_keywords = ["laboratory", "flask", "beaker", "pipette", "burette", "chromatography",
                                "spectroscopy", "nmr", "ir", "mass spec", "uv-vis", "distillation",
                                "extraction", "filtration", "crystallization", "centrifuge", "calorimetry",
                                "electrospray", "maldi", "gc-ms", "lc-ms", "hplc", "ftir", "raman", "xps",
                                "auger", "xrd", "sem", "tem", "afm", "coupling constant", "chemical shift",
                                "singlet", "doublet", "triplet", "multiplet", "parts per million", "ppm",
                                "retention factor", "rf value", "western blot", "pcr", "elisa",
                                "electrophoresis", "oligonucleotide", "area", "diameter", "chromatogram",
                                "retention time", "mobile phase", "stationary phase", "beer-lambert law",
                                "molar absorptivity", "monochromator"]

        analytical_chemistry_keywords = ["stoichiometry", "mole", "avogadro", "yield", "hydrolysis",
                                         "combustion", "synthesis", "decomposition", "precipitation", "neutralization","analyte",
                                         "titrant", "equivalence point", "end point", "standardization", "primary standard",
                                         "gravimetry", "gravimetric analysis", "masking agent", "limiting reactant","limiting reagent",
                                         "excess reactant", "theoretical yield", "percent yield", "empirical formula", "molecular formula",
                                         "molar mass", "equivalence factor", "ideal gas law"]

        general_chemistry_keywords = ["chemistry", "chemical", "atom", "molecule", "element", "compound",
                                       "mixture", "solution", "solvent", "solute", "concentration", "molarity",
                                       "molality", "density", "mass", "aqueous","electron", "proton", "neutron",
                                       "nucleus", "orbital", "shell", "valence", "electronegativity", "ionization",
                                       "affinity", "isotope", "ion", "cation", "anion", "plasma", "transition metal",
                                       "lanthanide", "actinide", "metalloid"]


        #hardcoded if/else block that compares query words to hardcoded keyword list and then
        if any(self.keyword_match_filter(i, query_search) for i in abstract_algebra_and_number_theory_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Abstract Algebra and Number Theory[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in linear_algebra_and_vector_calculus_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Linear algebra and Vector calculus[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in calculus_and_real_analysis_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Calculus and Real Analysis[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in diff_eq_and_math_based_physics_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki"
            ]
            console.print("[dark_orange3]Category[/dark_orange3] [bright_green]Differential Equations[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in geometry_and_topology_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Geometry and Topology[bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in advanced_topology_and_differential_geometry_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Advanced Topology and Differential Geometry[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in statistics_and_probability_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Statistics and Probability[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in combinatronics_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Combinatronics[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in general_math_keywords):
            filtered_search_domains = [
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://en.wikipedia.org/w/index.php?search={web_query}&title=Special:Search&ns0=1"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]General Mathematics[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in physical_chem_and_quantum_mechanics_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Physical Chemistry[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in thermodynamics_and_kinetics_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Thermodynamics and Kinetics[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in inorganic_chemistry_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Inorganic Chemistry[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in electrochemistry_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Electrochemistry[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in general_organic_chemistry_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Organic Chemistry[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in sterochemistry_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Sterochemistry[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in reaction_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Reactions[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in lab_methods_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Lab Techniques[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in analytical_chemistry_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]Analytical Chemistry[/bright_green]")
        elif any(self.keyword_match_filter(i, query_search) for i in general_chemistry_keywords):
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}",
                f"https://en.wikipedia.org/w/index.php?search={web_query}&title=Special:Search&ns0=1"]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]General Chemistry[/bright_green]")
        else:
            filtered_search_domains = [
                f"https://chem.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://www.name-reaction.com/{web_query}",
                f"https://organicchemistrydata.org/search/?q={web_query}",
                f"https://www.masterorganicchemistry.com/?s={web_query}",
                f"https://stenutz.eu/chem/search.php?n={web_query}",
                f"https://dlmf.nist.gov/search/search?q={web_query}",
                f"https://mathworld.wolfram.com/search/?query={web_query}",
                f"https://math.libretexts.org/Special:Search?qid=&fpid=230&fpth=&query={web_query}&type=wiki",
                f"https://en.wikipedia.org/w/index.php?search={web_query}&title=Special:Search&ns0=1"
            ]
            console.print("[dark_orange3]Category:[/dark_orange3] [bright_green]General[/bright_green]")



        results = []

        try:
            console.print(f"[dark_orange3]Websources successfully found for:[/dark_orange3] [bright_green]'{query}'[/bright_green]")

            for url in filtered_search_domains:
                results.append(url)

        except Exception as e:
            console.print(f"[bright_red]Search Error: {e} [/bright_red]")

        timer_end = time.time() - timer_start
        console.print(f"[deep_pink1]Search took: {timer_end:.6f} seconds [/deep_pink1]\n")
        return results

    #helper function that cleans up and collects "good" (valid) internal content urls
    def add_links(self, anchor_tags, current_url, current_host_site, max_links, seen_urls, seen):

        #loopps through anchor tags
        for i in anchor_tags:

            #building href (hypertext reference) for each anchor tag to see if the tag points to a content or not
            href = i.get("data-ctorig") or i.get("href")
            if not href:
                continue

            href = href.strip()
            if not href or href.startswith("#"):
                continue

            #building url defininitions as well as parsed url link for each internal url link so that they can be handled later
            full_url = urllib.parse.urljoin(current_url, href)
            full_url, _ = urllib.parse.urldefrag(full_url)
            parsed_link = urllib.parse.urlparse(full_url)

            #breaks for loop if the link is and http or if the internal link the exact same as the current host site
            if parsed_link.scheme not in ("http", "https"):
                continue
            if parsed_link.netloc.lower().removeprefix("www.") != current_host_site:
                continue


            #checks url against not useful html tags and skips that url if it has any of those tags
            lower_url = full_url.lower()
            if any(bad in lower_url for bad in self.ignored_htmls_tags):
                continue

            #skips over a url if it's anchor text isn't long enough to be meaningful and indicate relevant information
            link_text = i.get_text(" ", strip=True)
            if len(link_text) < 3:
                continue

            #checks if the url being looked at has already been looked at or not, appends it to the list of seen urls if it has not been
            if full_url not in seen:
                seen.add(full_url)
                seen_urls.append(full_url)
                if len(seen_urls) >= max_links:
                    return True
        return False


        
    #helper functoin that pulls internal search urls which point to actual content, this is needed since the new direct-to-endpoint search functionality yields a bunch of internal search pages that all have internal links that point to pages containing content on the host website
    def internal_url_extraction(self, html_content, current_url, maxlinks):
        #declares a soup variable using BS that makes html content into a serachable entity
        soup = BeautifulSoup(html_content, "html.parser")
        
        #gets current url
        parsed_current_url = urllib.parse.urlparse(current_url)
        
        #defines the current host site using the netlocation built in function, also removes the www prefix from sites since that's a given atp
        current_host_site = parsed_current_url.netloc.lower().removeprefix("www.")

        #list of urls that have been seen by the function
        seen_urls = []

        #set of seen urls
        seen = set()

        selectors = self.site_specific_CSS_selectors.get(current_host_site, [])

        #loops through specific CSS selectors and if a tag matches, sends it to the link add helper function which does it's thing and returns the updated list of seen urls
        for i in selectors:
            matched_tags = soup.select(i)
            if matched_tags and self.add_links(matched_tags, current_url, current_host_site, maxlinks, seen_urls, seen):
                return seen_urls


        #removes html junk from any unseen url
        if not seen_urls:
            for junk in soup(["script", "style", "nav", "header", "footer", "aside", "form"]):
                junk.decompose()

            #defines what the actual relevant content from a webpage is using a series of soup filters
            content = (
                soup.find("main") or soup.find(id="mw-content-text") or soup.find(id="main-content")
                or soup.find(class_="mt-content-container") or soup.find(id="content") or soup.body or soup
            )

            self.add_links(content.find_all("a", href = True), current_url, current_host_site, maxlinks, seen_urls, seen)

        return seen_urls




    def extract(self, urls):
        results_list = []


        with sync_playwright() as p:

            #launches headless chrome browswer with necessary tags to "trick" websites into thinking a user is visiting them
            browser = p.chromium.launch(
                headless = True,
                args=["--disable-blink-features=AutomationControlled", "--window-size=1920,1080"]
            )
            context = browser.new_context(
                user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080}
            )


            #new search logic, loops through each site and url in the list of urls returned by the search function
            for site_idx, search_url in enumerate(urls, start=1):
                #loading page
                page = context.new_page()

                
                try:
                    parsed_url = urllib.parse.urlparse(search_url)
                    domain = parsed_url.netloc
                    safe_domain = re.sub(r"[^a-zA-Z0-9]+", "_", domain)
                    console.print(f"[slate_blue1]Visiting page ({site_idx}/{len(urls)}): {domain}[/slate_blue1]")

                    #calling js loader to allow javascript elements to load
                    self.js_loader(page, search_url, timeout=20000)


                    #if the search result is a direct page just scrapes the content off that page and appends it to the content list
                    if not self.is_search(page.url):
                        console.print(f"[slate_blue1]Search landed directly on an article for {page.url}[/slate_blue1]")
                        results_list.append({"url":page.url,"content":page.content()})
                        continue

                    #if the search result is not a direct page, storing content of the internal search result and then calling the internal link extraction function
                    search_html = page.content()

                    
                    #***************CHANGE THE VALUE OF MAXLINKS IF YOU WANT TO INCREASE THE NUMBER OF SEARCH RESULTS PULLED FROM EACH WEBSITE**************
                    article_urls = self.internal_url_extraction(search_html, page.url, maxlinks=2)

                    #if the internal search url function returns False, extract prints a statement saying that no internal links weere found
                    if not article_urls:
                        console.print(f"[slate_blue1]No internal links found on: {domain}[/slate_blue1]")

                    #if the internal search url function returns true, outputs the number of links found on that domain
                    console.print(f"[slate_blue1]Found {len(article_urls)} internal links on: {domain}[/slate_blue1]")
                    
                    #outputting each internal link pulled from the internal search function
                    for i in article_urls:
                        console.print(f"-> {i}\n")

                    #loops through internal links returned by internal search function
                    for article_idx, article_url in enumerate(article_urls, start = 1):
                        try:
                            #loading JS content for each internal link
                            self.js_loader(page, article_url, timeout=20000)

                            #defining and pull the html content from each internal link
                            article_html = page.content()

                            #appending the scraped content from each internal link
                            results_list.append({"url":page.url, "raw_content":article_html})
                            
                        #error message output if scraping internal link failed
                        except Exception as article_error:
                            console.print(f"[bright_red]Error for article {article_url}: {article_error}[/bright_red]\n")

                #error message output if a search url failed
                except Exception as e:
                    console.print(f"[bright_red] Error at endpoint: {search_url}: {e}[/bright_red]\n")

                finally:
                    page.close()
                    

            context.close()
            browser.close()

        return {"results": results_list}
