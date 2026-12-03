# HOW TO RUN RUN PROJECT LULU YOURSELF

### Applications needed:
 - Ollama, availabe for download at: https://ollama.com/download

    (*ollama is needed to actually get the program to run*)

    After downloading Ollama on your machine, a model download is necessary, the specific model needed is: granite4:350m
    Model page: https://ollama.com/library/granite4:350m (follow the instructions on the model page to get it installed)

 - VSCode *(or a comparable IDE, but VSCode is simplest)*, availabe for download at: https://code.visualstudio.com/download

    (*VSCode (or similar) is needed to get the program running, as a .exe for the program doesn't exist yet)*


 ### Python Packages needed
 1. ollama
 2. customtkinter
 3. dotenv
 4. pylatexenc
 5. rich
 6. tavily
 7. pillow
 9. torch
 10. scikit-learn
 11. easyocr
 12. playwright
 13. bs4

 * To install the python packages run the following command using (ctrl + shift + v) in the vscode terminal
    ``` 
    pip install ollama customtkinter dotenv pylatexenc rich tavily pillow torch scikit-learn easyocr playwright bs4
    ```


 # HOW TO BUILD AND RUN IN VSCODE

 1. Create a new empty folder on your device, then open VSCode (or your IDE of choice) and open that empty folder. Once this is done, you will need to clone the repository from git using the following command: 
 ```
 git clone https://github.com/xiangwanmath/MATH215_Fall2026.git
 ``` 

 2. After cloning the repository into the empty folder in VSCode, navigate to the folder within the repository labeled "Felix_Veryovkin-Schmeling"

 3. Before attempting to run Project LULU, make sure Ollama is installed if it hasn't been already been installed by simply typing
 ```
 ollama
 ```
  in the VSCode terminal, if the command doesn't fail, Ollama is installed, if the command does fail, install Ollama following the instructions available at: https://ollama.com/download. After Ollama installed, run the following command to download the neccessary model to run Project LULU:
 ```
ollama pull granite4:350m
 ```

4. Make sure all the neccessary python packages are installed by typing the following into the VSCode terminal:
```
pip install ollama customtkinter dotenv pylatexenc rich tavily pillow torch scikit-learn easyocr playwright bs4
```
  Pip will automaticall installed any packages that are missing and will no re-install packages that are already present.

5. After installing all the neccessary python packages, ensure that the playwright chromium headless browser is installed using the following command:

```
python -m playwright install chromium
```

5. Now Project LULU should be ready to run, simply type the following into the VSCode terminal:
```
python main.py
```