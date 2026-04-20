# import libraries
import pandas as pd
import plotly.express as px
import datetime as dt
import sqlalchemy as alch
from sqlalchemy import create_engine, text
# from dotenv import load_dotenv
import os
import warnings
warnings.filterwarnings('ignore')


def date_str_validate():
    """
    Validate date format from user's input
    """
    while True:
        date = input("Enter the date (YYYY-MM-DD) or 'today': ")
        if date == 'today':
            date = dt.date.today()
            break
        try: 
            date = dt.date.fromisoformat(date)
            break
        except:
            print("Incorrect d`ata format, should be YYYY-MM-DD")
            continue
    return date

def add_expense(name, date, desc, amount):
    
    try:
        df = pd.read_csv(f"{name}.csv")
    except:
        df = pd.DataFrame(columns=['date','description','category','amount'])



    while True:
        # date = date_str_validate()

        # desc = input("What have you spent on? ")
        if desc in ['cloth', 'watch', 'shoes', 'shirt', 'pants','skirt', 'dress', 'hat']:
            cat = 'Shopping'
        elif desc in ['lidl', 'kaufland', 'food', 'veggies', 'meat', 'eggs', 'milk', 'aldi', 'edeka', 'rewe', 'penny', 'netto']:
            cat = 'Food & Grocery'
        elif desc in ['meals', 'meal', 'drink','coffee','bakery', 'cake']:
            cat = 'Bar & Restaurants'
        elif desc in ['bus', 'flight','train','taxi']:
            cat = 'Transport & Car'
        elif desc in ['rent', 'apartment']:
            cat = 'Rent'
        elif desc in ['stock','fund','bond','investment','invest','Scalable Capital','Trade Republic','scalable','trade republic']:
            cat = 'Investments'
        elif desc in ['emergency fund','saving']:
            cat = 'Savings'
        elif desc in ['withdraw', 'cash']:
            cat = 'Cash'
        elif desc in ['ATM']:
            cat = 'ATM'
        elif desc in ['accommodation','room','hostel','hotel', 'airbnb']:
            cat = 'Travel'
        elif desc in ['internet']:
            cat = 'Household & Utilities'
        elif desc in ['rossmann', 'dm', 'mueller']:
            cat = 'Healthcare & Drug' 
        elif desc in ['book', 'journal', 'notebook', 'study', 'course','seminar','coaching']:
            cat = 'Personal Development' 
        elif desc in ['donation']:
            cat = 'Giving'       
        else:
            cat = 'Other'
            
        # while True:
        #     try:
        #         amount = float(input("How much did you spend? "))
        #         break
        #     except:
        #         print("Please enter a valid number")

        # data = [[date, desc, cat, amount]]
        # new_df = pd.DataFrame(data, columns=['date','description','category','amount'])
        # recent_data = pd.concat([recent_data, new_df], ignore_index=True)
        # df = pd.concat([df,new_df], ignore_index = True)

        new_row = pd.DataFrame([[date, desc, cat, amount]],
                            columns=['date','description','category','amount'])

        df = pd.concat([df, new_row], ignore_index=True)
        df.to_csv(f"{name}.csv", index=False)
        done = input('Type "done" when finish or "else" to add more items >> ')   
        if done == 'done':
            break   
        else:
            continue
            
    
    # print("LASTEST FIVE EXPENSES: \n",df.tail(5),"\nGood day! "+name+"\nNEWLY ADDED ITEM(S): \n",recent_data)

    # return df, recent_data, name

    return df, new_row
    
    # recent_data = pd.DataFrame(columns=['date','description','category','amount'])
    
def analyze_expense(df):
    """
    Takes dataframe and returns Plotly figures for Streamlit UI
    """

    # --- ensure correct types ---
    df['date'] = pd.to_datetime(df['date'])

    # --- time features ---
    df['year_month'] = df['date'].dt.to_period('M').astype(str)
    df['year'] = df['date'].dt.strftime('%Y')

    # --- aggregations ---
    grouped_m = (
        df.groupby(['category'])['amount']
        .mean()
        .round(2)
        .sort_values(ascending=False)
        .reset_index()
    )

    grouped_y_sum = (
        df.groupby(['year','category'])['amount']
        .sum()
        .round(2)
        .reset_index()
        .sort_values(['year','amount'])
    )

    # --- charts ---

    # 1. Pie chart (average by category)
    fig_pie = px.pie(
        grouped_m,
        values='amount',
        names='category',
        title="Average Monthly Expenses"
    )

    # 2. Monthly total
    fig_monthly = px.bar(
        df,
        x='year_month',
        y='amount',
        color='category',
        labels={'amount':'Total Amount', 'year_month':'Date'},
        title='Monthly Total Expenses'
    )

    # 3. Yearly category breakdown
    fig_yearly = px.bar(
        grouped_y_sum,
        x='year',
        y='amount',
        color='category',
        labels={'amount':'Amount', 'year':'Year'},
        title="Yearly Total Expenses by Category"
    )

    # --- RETURN instead of saving ---
    return fig_pie, fig_monthly, fig_yearly
#### Write data on SQL server
# set up environment
# load_dotenv()
# user="root", sql_password ="12345678"
db_name = 'budget'
engine = alch.create_engine("sqlite:///expenses.db")
cur = engine.connect()
# cur = engine.connect()

def write_to_sql(df, name, recent_data=None):
    
    """
    USER'S EXPENSES DATA WILL BE STORED IN A SQL DATABASE UNDER USER'S NAME
    """
        
    # create a table in the database if not exists
    name = name.replace(" ", "_").lower()
    cur.execute(text(
    """
    CREATE TABLE IF NOT EXISTS {name = name.replace(" ", "_")} (
    id INTEGER PRIMARY KEY,
    date DATE,
    description TEXT,
    category TEXT,
    amount FLOAT);
    """))
    
    # write data to SQL database
    try:
        recent_data.to_sql(f'{name}', con=engine, if_exists='append', chunksize=2000, index=False)
    except:
        df.to_sql(f'{name}', con=engine, if_exists='replace', chunksize=2000, index=False)


def main():
    action = input("""
    Enter '1' to ADD expense \n
    Enter '2' to VIEW your expenses:
    
    """)
    if action == '1':
        df, recent_data, name = add_expense()
        # write_to_sql(df, name, recent_data)
        analyze_expense(df)
    else:
        try:
            name = input("Your name: ")
            df = pd.read_csv(f'{name}.csv')
        except:
            df = pd.DataFrame(columns=['date','description','category','amount'])
        analyze_expense(df)

if __name__ == "__main__":
    main()