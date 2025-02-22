# this file __init__ will run first on our program so when we import fom Website in other direction it will import from this file
from flask import Flask, render_template
app = Flask(__name__)

#if we import certain file then python is going to execute what is inside that file 
from Website import routes