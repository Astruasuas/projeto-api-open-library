import requests
import json

url = 'https://openlibrary.org/search.json?q=urban+fantasy'

headers = {
    "User-Agent" : "API Exercise (ruanpalestini.rp@gmail.com)" 
}

response = requests.get(url)
response_json = response.json()

print(json.dumps(response.json()['docs'][0], indent=2))