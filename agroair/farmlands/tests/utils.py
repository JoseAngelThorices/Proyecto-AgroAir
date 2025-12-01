import os

import pandas as pd


def load_df_from_csv(csv_path):
    dir_path = os.path.dirname(os.path.abspath(__file__))
    csv = '{}/{}'.format(dir_path, csv_path)
    return pd.read_csv(csv)


def clean_df(df):
    df = df.set_index('UTC')
    df.index = pd.to_datetime(df.index)
    df[df.columns] = df[df.columns].apply(pd.to_numeric)
    df = df.where((pd.notnull(df)), None)
    return df
