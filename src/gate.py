# Pluggable gate interface
import requests

class Gate:
    def __init__(self):
        self.api_url = 'https://sonarcloud.io/api/issues/search?projectKeys=hafsa-54_Night-shift-trust-escrow&branch=main'

    def check_issues(self):
        # Logic to call SonarQube and retrieve issues
        response = requests.get(self.api_url)
        return response.json()
