import json
from datetime import datetime, timedelta
import requests
import os
import pandas as pd
import time

def fetch_data(url, headers, retries=5, delay=2):
    for attempt in range(retries):
        try:
            print(f"🌐 Attempt {attempt+1}: GET {url}", flush=True)
            response = requests.get(url, headers=headers, timeout=10)  # <--- ADD TIMEOUT

            print(f"✅ Response {response.status_code}", flush=True)

            if response.status_code == 500:
                print(f"Server error 500, retrying...", flush=True)
                time.sleep(delay)
                continue

            response.raise_for_status()
            return response

        except requests.exceptions.Timeout:
            print(f"⏰ Timeout on attempt {attempt+1}", flush=True)
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}", flush=True)

        time.sleep(delay)

    raise Exception(f"Failed to fetch data after {retries} attempts.")



class Report:
    def __init__(self,choice):


        self.venues = {
            4:{
                'venue': 'Vic Theatre',
                'venue_id': '5135',
                'csv_file_path': './data/The Vic Theatre Live 2025.xlsx',
                'folder_name': 'VIC_THEATRE',
                'url': '',
                'detail_sheet_link': '',
                'summary_sheet_link': '',
                'total_sheet_link': '',
            },
        }
        # choice = int(input("Select Venue:\nWrigley Field->1\nFenway Park->2\nFenway Park Outer->3"))
        
        self.selected_venue = self.venues[choice]
        print(f"Selected Venue:{self.selected_venue['venue']}")
        

        # Use an earlier date for testing - set to 2024-01-15
        self.current_date = datetime(2025, 2, 5)
        self.current_date_str = self.current_date.strftime("%Y-%m-%d")
        
        sheet_name = self.current_date.strftime("%B %d")

        if not os.path.exists(self.selected_venue['csv_file_path']):
            raise FileNotFoundError(f"Sheet not found: {self.selected_venue['csv_file_path']}")

        if self.selected_venue['csv_file_path'].lower().endswith(".csv"):
            df = pd.read_csv(self.selected_venue['csv_file_path'])
        else:
            df = pd.read_excel(self.selected_venue['csv_file_path'])
        event_data = df.values.tolist()

        event_facility_data = []

        header_row_index = None
        for idx, row in enumerate(event_data[:10]): 
            if "SPOT" in row or "PRICE" in row:
                header_row_index = idx
                break


        if header_row_index is not None:
            headers = event_data[header_row_index]
            print(f"Headers detected on row {header_row_index + 1}: {headers}")

            headers_normalized = [
                str(header).strip().lower() if header is not None else ""
                for header in headers
            ]

            id_index = headers_normalized.index("facility id") if "facility id" in headers_normalized else None
            facility_index = headers_normalized.index("spot") if "spot" in headers_normalized else None
            price_index = headers_normalized.index("price") if "price" in headers_normalized else None
            lowest_price_index = headers_normalized.index("lowest price") if "lowest price" in headers_normalized else None
            sold_index = headers_normalized.index("sold") if "sold" in headers_normalized else None
            left_index = headers_normalized.index("left") if "left" in headers_normalized else None
            all_index = headers_normalized.index("all") if "all" in headers_normalized else None
            group_index = headers_normalized.index("group") if "group" in headers_normalized else None  

            print(f"Detected indices -> ID: {id_index}, Facility: {facility_index}, Price: {price_index}, Lowest Price: {lowest_price_index}, Sold: {sold_index}, Left: {left_index}, All: {all_index}, Group: {group_index}")

            for idx, row in enumerate(event_data[header_row_index + 1:], start=header_row_index + 2):
                try:
                    # Skip fully empty rows silently
                    if not any(str(cell).strip() for cell in row):
                        continue

                    # Skip rows with missing or invalid Facility ID
                    if id_index is None or len(row) <= id_index or not row[id_index] or not str(row[id_index]).isdigit():
                        continue

                    facility_id = int(row[id_index])
                   

                    facility = row[facility_index] if facility_index is not None and len(row) > facility_index else None

                    price = 0
                    if price_index is not None and len(row) > price_index and row[price_index]:
                        price_str = str(row[price_index]).replace("$", "").strip()
                        price = float(price_str) if price_str.replace('.', '', 1).isdigit() else 0

                    lowest_price = 0
                    if lowest_price_index is not None and len(row) > lowest_price_index and row[lowest_price_index]:
                        lowest_price_str = str(row[lowest_price_index]).replace("$", "").strip()
                        lowest_price = float(lowest_price_str) if lowest_price_str.replace('.', '', 1).isdigit() else 0

                    sold = int(row[sold_index]) if sold_index is not None and row[sold_index] and str(row[sold_index]).isdigit() else 0
                    left = int(row[left_index]) if left_index is not None and row[left_index] and str(row[left_index]).isdigit() else 0
                    all_value = int(row[all_index]) if all_index is not None and row[all_index] and str(row[all_index]).isdigit() else None
                    group = row[group_index] if group_index is not None and len(row) > group_index else "Unknown"

                    event_facility_data.append([facility_id, facility, price, lowest_price, sold, left, all_value, group])
                except ValueError as ve:
                    continue

            columns = ['Id', 'Facility', 'Price', 'Lowest_Price', 'Sold', 'Left', 'All', 'Group']
            self.venue_df = pd.DataFrame(event_facility_data, columns=columns)


        else:
            print("Header row containing 'SPOT' or 'PRICE' not found. Please check the data structure.")



        # Conditionally add fullSubGroup if Group and SubGroup are present
        # if has_group and has_subgroup:
        #     self.venue_df['fullSubGrop'] = self.venue_df['Group'] + '_' + self.venue_df['SubGroup']
        
        # Filter based on specific venue needs
        if self.selected_venue['folder_name'] == 'FENWAY_PARK':
            self.venue_df = self.venue_df[self.venue_df['Group'] != 'outer']
        elif self.selected_venue['folder_name'] == 'FENWAY_PARK_OUTER':
            self.venue_df = self.venue_df[self.venue_df['Group'] == 'outer']
        
        self.venue_df = self.parse_csv(self.venue_df)
        
        self.prev_sale_df = None
        self.total_sale = 0
        
        print("1")
        MAX_INVENTORY = 50
        full_data = dict({})
        full_data['Id'] = []
        full_data['facility'] = []
        for i in range(MAX_INVENTORY):
            full_data[f'price_{i+1}'] = [0 for j in range(len(self.venue_df))]
            full_data[f'{i+1}_sold_at'] = [0 for j in range(len(self.venue_df))]
        for v in self.venue_df.loc[:,'Facility'].values:
            full_data['facility'].append(v)
        for v in self.venue_df.index.values:
            full_data['Id'].append(v)
        self.full_data_df = pd.DataFrame(full_data)
        # self.full_data_df.set_index('Id', inplace=True)
        self.total_df = pd.DataFrame([0.0],columns=['total'])

        
        # detail_spreadsheet = self.client.open_by_url(self.selected_venue['detail_sheet_link'])
        # summary_spreadsheet = self.client.open_by_url(self.selected_venue['summary_sheet_link'])
        # total_spreadsheet = self.client.open_by_url(self.selected_venue['total_sheet_link'])
        # self.detail_worksheet,detail_new_worksheet = self.get_worksheet_from_backend(sheet_name,detail_spreadsheet,'detail')
        # self.summary_worksheet,summary_new_worksheet = self.get_worksheet_from_backend(sheet_name,summary_spreadsheet,'summary')
        # self.total_worksheet,total_new_worksheet = self.get_worksheet_from_backend(sheet_name,total_spreadsheet,'total')
        
        # if detail_new_worksheet:
        #     self.save_df_to_worksheet(self.detail_worksheet,self.full_data_df)
        # else:
        #     self.full_data_df = self.convert_worksheet_to_dataframe(self.detail_worksheet)
        
        
        # for i in range(MAX_INVENTORY):
        #     self.full_data_df[f'price_{i+1}'] = self.full_data_df[f'price_{i+1}'].apply(lambda x:float(x))
        #     # print(self.full_data_df[f'{i+1}_sold_at'])
        #     self.full_data_df[f'{i+1}_sold_at'] = self.full_data_df[f'{i+1}_sold_at'].apply(lambda x:float(x))
        
        # for v in self.venue_df.index.values:
        #     self.full_data_df['Id'] = self.full_data_df['Id'].apply(lambda x:int(x))
        # self.full_data_df.set_index('Id', inplace=True)
        
        
        # if total_new_worksheet:
        #     self.save_df_to_worksheet(self.total_worksheet,self.total_df)
        # else:
        #     self.total_df = self.convert_worksheet_to_dataframe(self.total_worksheet)
        # # print(self.full_data_df)
        # self.total_df['total'] = self.total_df['total'].astype(float)
        # Initialize missing variables for compatibility
        self.total_sale = 0.0
        self.directory_path = f"{self.selected_venue['folder_name']}_{self.current_date_str}"
        os.makedirs(self.directory_path, exist_ok=True)
    

    

    def parse_csv(self,df):
        df.dropna(inplace=True)
        df.loc[:,'Id'] = [int(value) for value in df.loc[:,'Id'].values]
        df.set_index('Id', inplace=True)
        return df


    
    def generate_report(self):
        with open('./data/token.json', 'r') as file:
            tokens = json.load(file)
        flex_auth = tokens["flex_token_data"]["token_type"] + " " + tokens["flex_token_data"]['access_token']
        
        headers = {
            'Authorization': flex_auth,
            'Content-Type': 'application/json'
        }
        
        current_data = dict({
            'SPOT': [],
            'GROUP': [],
            'spots SOLD': [],
            'spots LEFT': [],
            'Total Spots': []
        })
        
        keys = self.venue_df.index.values
        # Check for duplicate indices
        duplicates = self.venue_df[self.venue_df.index.duplicated(keep=False)]
        if not duplicates.empty:
            print("Duplicate IDs found in venue_df index:")
            print(duplicates)
        else:
            print("No duplicate IDs found.")

        result_dict = self.venue_df.to_dict(orient='index')
        total_places = len(keys)
        
        inside_result = ""
        current_sale = 0
        current_spots_sold = 0
        spots_canceled = 0
        total_stalls = 0
        event_starts = None
        event_ends = None
        inventory_mismatch_facilities = []
    
        all_events = {}
        facility_responses = {}

        max_attempts = 4
        attempts = 0
        event_fetched = False

        while attempts < max_attempts and not event_fetched:
            key = keys[attempts]
            facility_id_int = int(key)
            # Calculate end date by adding 1 day to current_date
            end_date = self.current_date + timedelta(days=1)
            end_date_str = end_date.strftime("%Y-%m-%d")
            url = f'https://spothero.com/api/v1/facilities/{facility_id_int}/tiered-event-rating-rules/?from_date={self.current_date_str}&to_date={end_date_str}&destination_id={self.selected_venue["venue_id"]}&page=1'
            response = fetch_data(url, headers=headers)

            if response.status_code == 200:
                data = response.json()
                print(data)
                facility_responses[key] = data

                for event in data['data']['results']:
                    event_id = event['event_id']
                    event_title = event['event_title']
                    event_start = event['event_starts'].replace('T', ' ')
                    all_events[event_id] = (event_title, event_start)

                if all_events:
                    event_fetched = True
            else:
                print(f"Attempt {attempts + 1}: Failed to fetch events from Facility ID {facility_id_int}")

            attempts += 1

        if not all_events:
            print("Failed to fetch events after multiple attempts.")
            # raise Exception("No events found")    # or return empty result
            return {
                "venue": self.selected_venue['venue'],
                "date": self.current_date_str,
                "details": [],
                "error": "No events found"
            }


        print("\nAvailable Events:")

        event_options = []
        for idx, (event_id, (title, start)) in enumerate(all_events.items(), 1):
            event_info = f"{idx}. {title} at {start}"
            event_options.append(event_info)
            
        for event in event_options:
            print(event)

        selected_event_id = list(all_events.keys())[0]


        for index, key in enumerate(keys):
            facility = result_dict[key].get('Facility', 'N/A')  
            GROUP = result_dict[key].get('Group', 'N/A')  

            print(f'{index + 1}/{len(keys)}', end='\r')

            if key in facility_responses:
                data = facility_responses[key]
            else:
                facility_id_int = int(key)
                url = f'https://spothero.com/api/v1/facilities/{facility_id_int}/tiered-event-rating-rules/?from_date={self.current_date_str}&to_date={self.current_date_str}&destination_id={self.selected_venue["venue_id"]}&page=1'
                response = fetch_data(url, headers=headers)
                if response.status_code != 200:
                    continue
                data = response.json()
                facility_responses[key] = data

            current_data['SPOT'].append(facility)
            current_data['GROUP'].append(GROUP)
            current_data['spots SOLD'].append(0)
            current_data['spots LEFT'].append(0)
            current_data['Total Spots'].append(0)

            selected_event = next((event for event in data['data']['results'] if event['event_id'] == selected_event_id), None)
            if not selected_event:
                continue

            price_str = selected_event['current_tier']['price']
            number = float(price_str)
            event_starts = selected_event['event_starts'].replace('T', ' ')
            event_ends = selected_event['event_ends'].replace('T', ' ')

            tiers = selected_event['tiers']
            curr_inv = 0
            for tier in tiers:
                total_inv = tier['inventory']
                tier_price = float(tier['price']) / 100
                for j in range(total_inv):
                    curr_inv += 1
                    self.full_data_df.loc[key, f'price_{curr_inv}'] = tier_price

            total_spots = curr_inv
            current_data['Total Spots'][index] = total_spots
            c_n = selected_event['current_tier']['current_tier_number']
            u_n = selected_event['current_tier']['used_tier_inventory']

            spots_sold = sum(tier['inventory'] for i, tier in enumerate(tiers) if i < c_n - 1) + u_n
            spots_left = total_spots - spots_sold
            total_stalls += total_spots

            for spot_num in range(total_spots):
                sold_at_field = f'{spot_num + 1}_sold_at'
                if spot_num < spots_sold and self.full_data_df.loc[key, sold_at_field] == 0:
                    self.full_data_df.loc[key, sold_at_field] = self.full_data_df.loc[key, f'price_{spot_num + 1}']
                    inside_result += f"{self.full_data_df.loc[key, 'facility']} -> ${self.full_data_df.loc[key, sold_at_field]}\n"
                    self.total_sale += self.full_data_df.loc[key, sold_at_field]
                    current_sale += self.full_data_df.loc[key, sold_at_field]
                    current_spots_sold += 1
                elif spot_num >= spots_sold and self.full_data_df.loc[key, sold_at_field] != 0:
                    self.total_sale -= self.full_data_df.loc[key, sold_at_field]
                    self.full_data_df.loc[key, sold_at_field] = 0
                    inside_result += f"{self.full_data_df.loc[key, 'facility']} -> Canceled\n"
                    spots_canceled += 1

            current_data['spots SOLD'][index] = spots_sold
            current_data['spots LEFT'][index] = spots_left

        # Final summary
        sold = sum(current_data['spots SOLD'])
        left = sum(current_data['spots LEFT'])
        percentage = sold / (sold + left) * 100 if (sold + left) > 0 else 0
        summary_df = pd.DataFrame(current_data)

        for index, row in summary_df.iterrows():
            google_sheet_total = self.venue_df.loc[self.venue_df['Facility'] == row['SPOT'], 'All'].values[0] if 'All' in self.venue_df.columns else None
            if google_sheet_total is not None and google_sheet_total != row['Total Spots']:
                inventory_mismatch_facilities.append(f"{row['SPOT']} - Expected: {google_sheet_total}, Found: {row['Total Spots']}")
        
        mismatch_report = "\n".join(inventory_mismatch_facilities)
        
        if 'GROUP' in summary_df:
            grouped = summary_df.groupby('GROUP')[['spots LEFT']].sum()
        else:
            grouped = "Group data not available"
        

        
        # Initialize columns with default values
        self.full_data_df['spots SOLD'] = 0
        self.full_data_df['Total Spots'] = 0
        
        # Only assign values for facilities that exist in both DataFrames
        for idx, row in summary_df.iterrows():
            facility_name = row['SPOT']
            # Find matching facility in full_data_df
            matching_rows = self.full_data_df[self.full_data_df['facility'] == facility_name]
            if not matching_rows.empty:
                facility_id = matching_rows.index[0]
                self.full_data_df.loc[facility_id, 'spots SOLD'] = row['spots SOLD']
                self.full_data_df.loc[facility_id, 'Total Spots'] = row['Total Spots']
        # Google Sheets integration commented out for now
        # self.save_df_to_worksheet(self.summary_worksheet,summary_df)
        # self.save_df_to_worksheet(self.detail_worksheet,self.full_data_df.reset_index())
        
       
        current_time = self.current_date.replace(microsecond=0)
        formatted_percentage = "{:.2f}".format(percentage)
        # mismatch_str = "\n".join(inventory_mismatch_facilities)


        time1 = datetime.strptime(event_starts, "%Y-%m-%d %H:%M")
        time2 = current_time

        
        difference = None
        if self.selected_venue['venue'] == 'Fenway Park':
            difference = time1 - time2 - timedelta(hours=1)
            current_time = current_time + timedelta(hours=1)
        else:
            difference = time1 - time2

        difference_in_hours,difference_in_minutes = None,None
        event_diff_time = None
        if difference.total_seconds() < 0:
            seconds_in_day = difference.total_seconds()
            difference_in_hours = round(seconds_in_day/3600,2)
            # difference_in_minutes = (difference.total_seconds()) % 3600 // 60
            event_diff_time = f"Time till event starts: {float(difference_in_hours)} hours"
        else:
            seconds_in_day = difference.seconds
            difference_in_hours = seconds_in_day//3600
            difference_in_minutes = (difference.total_seconds()) % 3600 // 60
            event_diff_time = f"Time till event starts: {int(difference_in_hours)} hours and {int(difference_in_minutes)} minutes"
            stalls_left_to_sell = total_stalls*0.95 - sold
            if difference_in_hours!=0:
                event_diff_time+=f'\nRequired number of stalls to be sold per hour before target hour: {round(stalls_left_to_sell/difference_in_hours)}'

        average_sale_price = self.total_sale / sold if sold > 0 else 0
    

        result = f"""
######################################################################
{self.selected_venue['venue']} 
Date - {self.current_date_str}
Event Starts - {event_starts}
Event Ends - {event_ends}
Current Time - {current_time}
{event_diff_time}

Total Inventory - {total_stalls}
Sold - {sold} spots
Available - {left} spots

Discrepancies in Inventory:
{mismatch_report}

{current_spots_sold} spots sold and {spots_canceled} spots canceled

{inside_result}

Current Event Input % - {formatted_percentage}%
Revenue Generated at the moment - ${current_sale}
Total Revenue Generated - ${self.total_sale}
Average Sale Price - ${average_sale_price:.2f}

{grouped}
######################################################################\n\n"""
        return {
            "venue": self.selected_venue['venue'],
            "date": self.current_date_str,
            "event_start": event_starts,
            "event_end": event_ends,
            "total_inventory": total_stalls,
            "sold": sold,
            "left": left,
            "revenue": float(self.total_sale),
            "average_sale_price": float(average_sale_price),
            "group_summary": grouped.to_dict() if not isinstance(grouped, str) else {},
            "details": summary_df.to_dict(orient="records")
        }







