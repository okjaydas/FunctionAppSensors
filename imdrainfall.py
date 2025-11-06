import requests
import pandas as pd

def get_imd_rainfall_bangalore(district_id=<Bangalore_District_ID>):
    """
    Fetches daily rainfall data for the specified IMD district (Bengaluru Urban).
    Returns a DataFrame with fields: district, date, rainfall_mm.
    """
    url = f"https://mausam.imd.gov.in/api/districtwise_rainfall_api.php?id={district_id}"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    # Convert to DataFrame
    df = pd.DataFrame(data)
    # Normalize column names if needed
    df = df.rename(columns={
        "districtName": "district",
        "rainfall24hr": "rainfall_mm",
        "date": "date"
    })
    # Parse dates
    df['date'] = pd.to_datetime(df['date'], format="%Y-%m-%d")
    return df

# Example usage
if __name__ == "__main__":
    bangalore_id = 265  # Replace with actual Bengaluru Urban district ID
    df_blr = get_imd_rainfall_bangalore(bangalore_id)
    print(df_blr.head())
