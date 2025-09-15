import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

def get_html_text(url):
    response = requests.get(url)
    html_text = response.text
    return html_text

def get_soup(html_text):
    soup = BeautifulSoup(html_text, 'html.parser')
    return soup

def get_country_imo_data(country_code, verbose = False):
    imo_url = "https://www.imo-official.org/results.aspx"
    response = requests.get(imo_url)
    html_text = response.text
    soup = BeautifulSoup(html_text, 'html.parser')
    
    # Get all table rows (excluding header)
    rows = soup.find('table').find_all('tr')[2:]  # Skip 2 header rows

    # Get the links for country_code in the table and the year
    for row in rows:
        first_link = row.find('a')
        if first_link:
            temp_country_code = first_link.text  # Get country code from link text
            country_name = first_link.get('title')
            
            # Only process the desired country
            country_data = [] #list of tuples with year, rank, link
            if temp_country_code == country_code:
                print(f'{country_name} ({country_code})')
                
                tds = row.find_all('td')
                for i, td in enumerate(tds):
                    # Check if the td has content
                    if td.text.strip():
                        link = td.find('a')
                        year = link.get('title').split(' ')[-1]
                        print(f"  Year: {year}, Rank: {td.text.strip()}, (link: {link.get('href')})")
                        country_data.append((year, td.text.strip(), link.get('href')))
                    else:
                        continue
                return 200, {'message': 'Country found'}, country_data
    return 500, {'message': 'Country not found'}, None  # Found the desired country, so return 


def export_imo_data_to_csv(all_country_data, country_code):
    try:
        import pandas as pd
        export_df = pd.DataFrame(all_country_data[1:], columns = ['year', 'rank', 'link'])
        export_df.to_csv(f'{country_code}_imo_data.csv', index = False)
        return 200, {'message': 'Data exported to csv'}, export_df
    except Exception as e:
        return 500, {'message': f'Error exporting data to csv: {e}'}, None

def get_participant_data_from_page_link(page_link, verbose = False):
    html_text = get_html_text(page_link)
    soup = get_soup(html_text)
    try:
        all_rows = soup.find('tbody').find_all('tr')
    except Exception as e:
        print(f'Error finding all rows: {e}')
        return None
    year = page_link.split('=')[-1]
    all_participant_data = []
    for row in all_rows:
        first_link = row.find('a')
        participant_name = first_link.text
        row_entries = list(row.children)
        honors = row_entries[-1].text
        if verbose:
            print(f'{participant_name}, ({honors}), {year}')
        all_participant_data.append((participant_name, honors, year))
    return all_participant_data



def get_all_participants_data(list_of_links, very_verbose = False):
    all_participant_data = []
    for link in tqdm(list_of_links, desc = 'Processing links'):
        try:
            participant_data = get_participant_data_from_page_link(link, verbose = very_verbose)
            all_participant_data.extend(participant_data)
        except Exception as e:
            print(f'Error processing link: {link}')
            print(f'Error: {e}')
            continue
    return all_participant_data

def get_all_participants_data_from_country_code(country_code, verbose = False):
    resp = get_country_imo_data(country_code)
    country_data = resp[-1]
    all_participant_data = []
    for year, rank, suffix_link in tqdm(country_data[1:-1], desc = 'Processing links'):
        full_link = f'https://www.imo-official.org/{suffix_link}'
        try:
            participant_data = get_participant_data_from_page_link(full_link, verbose = verbose)
            all_participant_data.extend(participant_data)
        except Exception as e:
            print(f'Error processing link: {full_link}')
            print(f'Error: {e}')
            continue
    return all_participant_data