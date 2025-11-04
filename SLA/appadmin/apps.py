from django.apps import AppConfig


class AppadminConfig(AppConfig):
    name = 'appadmin'

import tkinter as tk

# import mysql.connector
# conn = mysql.connector.connect(
#     host="localhost",
#     user="root",
#     password="yourpassword",
#     database="yourdb"
# )

# import pandas as pd
# df = pd.read_csv("students.csv")
# print(df.head())

from flask import Flask
app = Flask(__name__)

@app.route("/")
def home():
    return "Hello from Flask!"

