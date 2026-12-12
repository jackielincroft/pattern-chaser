#!/usr/bin/env python
import os
import requests
import random
from dotenv import load_dotenv

# Read RAVELRY_USERNAME and RAVELRY_PASSWORD from the .env file
load_dotenv()

# Share one session across all requests so the connection to Ravelry gets reused
session = requests.Session()

class API:
   def __init__(self, url='https://api.ravelry.com'):
      self.username = os.environ.get('RAVELRY_USERNAME')
      self.password = os.environ.get('RAVELRY_PASSWORD')
      if not self.username or not self.password:
         raise RuntimeError('Missing Ravelry API credentials. Copy .env.example to .env and fill in your key.')
      self.url = url

   def search(self, query):
      r = session.get(self.url + query, auth=(self.username, self.password))
      return r.json()

   def search_pattern(self, id):
      r = session.get(self.url + '/patterns/' + str(id) + '.json', auth=(self.username, self.password))
      return r.json()

   def search_patterns(self, ids):
      '''fetches several patterns in a single request, and returns a list of pattern dictionaries'''
      id_strings = []
      for id in ids:
         id_strings.append(str(id))
      r = session.get(self.url + '/patterns.json?ids=' + '+'.join(id_strings), auth=(self.username, self.password))
      # the response maps each pattern id to its pattern dictionary
      return list(r.json()['patterns'].values())

   def list_of_ids(self, query):
      pat_list = self.search(query)['patterns']
      id_list = []
      for x in pat_list:
         id_list.append(x['id'])
      return id_list

   def num_pages(self, query):
      paginatory = self.search(query)['paginator']
      return paginatory['page_count']

   def list_of_ids_random_pg(self, query):
      paginator = self.search(query)['paginator']
      num_pages = paginator['page_count']
      rand_page = random.choice(range(1, num_pages + 1))
      new_query = query + "&page=" + str(rand_page)
      pat_list = self.search(new_query)['patterns']
      id_list = []
      for x in pat_list:
         id_list.append(x['id'])
      return id_list
