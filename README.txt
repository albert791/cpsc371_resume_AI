

#################### AI setup instructions ######################################

step 1:
-install all dependancies from requierments.txt

step 2:
- down load ollam https://ollama.com/download

step 3: 
- open the terminal and run the cmd: 
ollama pull gemma4

step 4:
-run the ollama app the app needs to be running on the computer for the AI to work

step 5: 
-go into ollamas settings and turn on expose ollama to network if you have not doe so before. this is nessacry for langgraph to find ollama

step 6:
-cd into the AI directory and run the cmd langgraph dev --allow-blocking

###################################################################################

################################ Resume generation working concept ###############################

- a json template resume_baseline.json stores the basic constant information of your resume (education, work experience, etc)

- based on the job you are looking for the AI will produe a resume in markdown ( a laTax like text markup format)

- pandoc or some other library will convert the resume into a pdf and or other format for you to edit as needed
###############################################################################################


#################### Web Scrapper instructions ############################################

step 1:
-install all dependancies from requierments.txt

step 2:
-in the terminal run the cmd :

playwright install

if you have not done so



#####################################################################################


########################################### general running instructions #######################################

once you have installed all nessacary dependencies and programs here is how to run the application

step 1: make sure Ollama is running on yur computer

step 2: open the terminal and cd into cpsc371_resume_AI/AI and then run the command: langgragh dev --allow-blocking

step 3: in a second terminal cd into cpsc371_resume_AI/django_frontend and run the command" py manage.py runserver
    - go to address http://127.0.0.1:8000/ in your browser to go to the web app
    - if this is your first time running the app you will need to run some setup commands found in the README in the django_frontend folder


##############################################################################################################