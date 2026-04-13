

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