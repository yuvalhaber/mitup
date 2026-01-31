"""
LinkedIn API Client
Handles authentication and posting to LinkedIn using the official API.
"""

import requests
import json
import webbrowser
from urllib.parse import urlencode
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LinkedInClient:
    """Client for interacting with LinkedIn API."""

    AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
    TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
    API_BASE = "https://api.linkedin.com/v2"

    # Required scopes for posting
    SCOPES = ["openid", "profile", "w_member_social"]

    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.access_token = self.config.get("linkedin", {}).get("access_token", "")
        self.user_id = None

    def _load_config(self) -> dict:
        """Load configuration from JSON file."""
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        raise FileNotFoundError(f"Config file not found: {self.config_path}")

    def _save_config(self):
        """Save configuration back to file."""
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

    def _get_headers(self) -> dict:
        """Get headers for API requests."""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
            "LinkedIn-Version": "202401"
        }

    def authenticate(self, redirect_uri: str = "http://localhost:8000/callback"):
        """
        Start OAuth 2.0 authentication flow.
        Opens browser for user authorization.
        """
        client_id = self.config["linkedin"]["client_id"]

        params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": " ".join(self.SCOPES),
            "state": "linkedin_agent_auth"
        }

        auth_url = f"{self.AUTH_URL}?{urlencode(params)}"

        logger.info("Opening browser for LinkedIn authentication...")
        logger.info(f"If browser doesn't open, visit: {auth_url}")

        # Start local server to catch callback
        auth_code = self._wait_for_callback(redirect_uri)

        if auth_code:
            self._exchange_code_for_token(auth_code, redirect_uri)
            return True
        return False

    def _wait_for_callback(self, redirect_uri: str) -> Optional[str]:
        """Wait for OAuth callback and extract authorization code."""
        auth_code = None

        class CallbackHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                nonlocal auth_code
                if "code=" in self.path:
                    auth_code = self.path.split("code=")[1].split("&")[0]
                    self.send_response(200)
                    self.send_header("Content-type", "text/html")
                    self.end_headers()
                    self.wfile.write(b"<html><body><h1>Authentication successful!</h1><p>You can close this window.</p></body></html>")
                else:
                    self.send_response(400)
                    self.end_headers()

            def log_message(self, format, *args):
                pass  # Suppress HTTP logs

        port = int(redirect_uri.split(":")[-1].split("/")[0])
        server = HTTPServer(("localhost", port), CallbackHandler)
        server.timeout = 120  # 2 minute timeout

        # Open browser
        webbrowser.open(f"{self.AUTH_URL}?{urlencode({'response_type': 'code', 'client_id': self.config['linkedin']['client_id'], 'redirect_uri': redirect_uri, 'scope': ' '.join(self.SCOPES), 'state': 'linkedin_agent_auth'})}")

        logger.info("Waiting for authentication callback...")
        server.handle_request()

        return auth_code

    def _exchange_code_for_token(self, code: str, redirect_uri: str):
        """Exchange authorization code for access token."""
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": redirect_uri,
            "client_id": self.config["linkedin"]["client_id"],
            "client_secret": self.config["linkedin"]["client_secret"]
        }

        response = requests.post(self.TOKEN_URL, data=data)

        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data["access_token"]
            self.config["linkedin"]["access_token"] = self.access_token
            if "refresh_token" in token_data:
                self.config["linkedin"]["refresh_token"] = token_data["refresh_token"]
            self._save_config()
            logger.info("Successfully authenticated with LinkedIn!")
        else:
            raise Exception(f"Failed to get access token: {response.text}")

    def get_user_info(self) -> dict:
        """Get current user's profile information."""
        response = requests.get(
            f"{self.API_BASE}/userinfo",
            headers=self._get_headers()
        )

        if response.status_code == 200:
            data = response.json()
            self.user_id = data.get("sub")
            return data
        else:
            raise Exception(f"Failed to get user info: {response.text}")

    def post(
        self,
        text: str,
        image_path: Optional[str] = None,
        visibility: str = "PUBLIC"
    ) -> dict:
        """
        Create a post on LinkedIn.

        Args:
            text: The post content
            image_path: Optional path to an image to include
            visibility: PUBLIC or CONNECTIONS

        Returns:
            API response dict
        """
        if not self.user_id:
            self.get_user_info()

        author = f"urn:li:person:{self.user_id}"

        post_data = {
            "author": author,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": text
                    },
                    "shareMediaCategory": "NONE"
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": visibility
            }
        }

        # If image is provided, upload it first
        if image_path:
            image_asset = self._upload_image(image_path, author)
            if image_asset:
                post_data["specificContent"]["com.linkedin.ugc.ShareContent"]["shareMediaCategory"] = "IMAGE"
                post_data["specificContent"]["com.linkedin.ugc.ShareContent"]["media"] = [{
                    "status": "READY",
                    "media": image_asset
                }]

        response = requests.post(
            f"{self.API_BASE}/ugcPosts",
            headers=self._get_headers(),
            json=post_data
        )

        if response.status_code in [200, 201]:
            logger.info("Post published successfully!")
            return response.json() if response.text else {"status": "success"}
        else:
            raise Exception(f"Failed to create post: {response.status_code} - {response.text}")

    def _upload_image(self, image_path: str, author: str) -> Optional[str]:
        """Upload an image to LinkedIn and return the asset URN."""
        # Step 1: Register upload
        register_data = {
            "registerUploadRequest": {
                "recipes": ["urn:li:digitalmediaRecipe:feedshare-image"],
                "owner": author,
                "serviceRelationships": [{
                    "relationshipType": "OWNER",
                    "identifier": "urn:li:userGeneratedContent"
                }]
            }
        }

        response = requests.post(
            f"{self.API_BASE}/assets?action=registerUpload",
            headers=self._get_headers(),
            json=register_data
        )

        if response.status_code not in [200, 201]:
            logger.error(f"Failed to register image upload: {response.text}")
            return None

        upload_info = response.json()
        upload_url = upload_info["value"]["uploadMechanism"]["com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"]["uploadUrl"]
        asset = upload_info["value"]["asset"]

        # Step 2: Upload the image
        with open(image_path, "rb") as f:
            image_data = f.read()

        upload_response = requests.put(
            upload_url,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/octet-stream"
            },
            data=image_data
        )

        if upload_response.status_code in [200, 201]:
            return asset
        else:
            logger.error(f"Failed to upload image: {upload_response.text}")
            return None

    def is_authenticated(self) -> bool:
        """Check if we have a valid access token."""
        if not self.access_token:
            return False

        try:
            self.get_user_info()
            return True
        except:
            return False


if __name__ == "__main__":
    # Test authentication
    client = LinkedInClient()

    if not client.is_authenticated():
        print("Not authenticated. Starting OAuth flow...")
        client.authenticate()

    user = client.get_user_info()
    print(f"Authenticated as: {user.get('name', 'Unknown')}")
