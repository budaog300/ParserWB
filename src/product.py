import pandas as pd
import json


class WBProduct:
    def __init__(self, data: dict):
        self.df = pd.DataFrame(data)
        self.write_to_excel_file(self.df, "products.xlsx")
        
    @staticmethod
    def read_from_excel_file(filename: str) -> pd.DataFrame:       
        return pd.read_excel(filename)
    
    @staticmethod
    def write_to_excel_file(df: pd.DataFrame, filename: str, sheet_name='WB products'):
        df.to_excel(filename, index=False, sheet_name=sheet_name)
        return df

    def filter_items(self, filename: str, outfile: str):
        df = self.read_from_excel_file(filename)
        filteres = (df["rating"] >= 4.5) & (df["price"] < 10000) & (df["features"].apply(self.check_country))
        if not filteres.empty:
            self.write_to_excel_file(df[filteres], outfile)
        return df[filteres]
    
    def check_country(self, data: json):
        try:
            data = json.loads(data)
            extra_data = data.get("Дополнительная информация")
            country = extra_data.get("Страна производства")
            return country == "Россия"
        except (json.JSONDecodeError, TypeError):
            return False
