import requests
import msgpack
import logging

logger = logging.getLogger(__name__)

class EndeeClient:
    def __init__(self, base_url="http://localhost:8080", auth_token=""):
        self.base_url = base_url.rstrip("/")
        self.auth_token = auth_token
        self.headers = {
            "Authorization": self.auth_token
        } if self.auth_token else {}

    def create_index(self, index_name, dim, space_type="l2", precision="int16"):
        url = f"{self.base_url}/api/v1/index/create"
        payload = {
            "index_name": index_name,
            "dim": dim,
            "space_type": space_type,
            "precision": precision
        }
        response = requests.post(url, json=payload, headers=self.headers)
        if response.status_code != 200:
            logger.error(f"Failed to create index: {response.text}")
        return response.status_code == 200

    def insert_vectors(self, index_name, vectors):
        """
        vectors: list of dicts with {'id': str, 'vector': list[float], 'meta': str}
        """
        url = f"{self.base_url}/api/v1/index/{index_name}/vector/insert"
        # We use JSON for simplicity in this demo, though msgpack is supported
        headers = {**self.headers, "Content-Type": "application/json"}
        response = requests.post(url, json=vectors, headers=headers)
        return response.status_code == 200

    def search(self, index_name, vector, k=5):
        url = f"{self.base_url}/api/v1/index/{index_name}/search"
        payload = {
            "vector": vector,
            "k": k,
            "include_vectors": True
        }
        headers = {**self.headers, "Content-Type": "application/json"}
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            # Endee search returns msgpack
            if response.headers.get("Content-Type") == "application/msgpack":
                return msgpack.unpackb(response.content)
            return response.json()
        return None

    def list_indexes(self):
        url = f"{self.base_url}/api/v1/index/list"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return response.json().get("indexes", [])
        return []

    def delete_index(self, index_name):
        url = f"{self.base_url}/api/v1/index/{index_name}/delete"
        response = requests.delete(url, headers=self.headers)
        return response.status_code == 200
