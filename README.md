# RowanSP2025
Rowan Senior Project 2025, Prof Baliga

Julie Gerber  
Neiloy Hossain  
Maddy Kunkle  
Tony Chen  
Trevor Wolffe  
Lisa Dane  
Tyler Walker  


<h3>Senior Project - PPST</h3>


**Installation instructions**

  <ol>
  <li>Clone this repository: <b>https://github.com/TylerTheTomato/RowanSP2025.git</b> </li>
  <li>In the folder RowanSP2025, create a virtual environment: <b>python -m venv venv</b> </li>
  <li>Activate the virtual environment:  <b>source venv/bin/activate</b></li>
  <li>Install dependencies:  <b>pip install django</b></li>
  <li>Install openpyxl: <b>./venv/bin/pip install openpyxl==3.1.3</b></li>
  <li>Perform migrations:  <b>./venv/bin/python3 manage.py makemigrations</b></li>
  <li>Migrate:  <b>./venv/bin/python3 manage.py migrate</b></li>
  <li>Install the fixture:  <b>python manage.py shell < fixture.py</b></li>
  <li>Run the project (either from the command line using  <b>./venv/bin/python3 manage.py runserver</b>) or from your IDE</li>

  </ol>
