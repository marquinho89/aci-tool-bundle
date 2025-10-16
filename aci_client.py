import os
import requests
import urllib3
from urllib.parse import quote
from dotenv import load_dotenv

load_dotenv()

APIC_URL = os.getenv("APIC_URL", "https://10.10.0.10").rstrip("/")
APIC_USER = os.getenv("APIC_USER", "admin")
APIC_PASS = os.getenv("APIC_PASS", "C1sco12345")
VERIFY_TLS = os.getenv("VERIFY_TLS", "false").lower() == "true"

if not VERIFY_TLS:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class ACIClient:
    def __init__(self, url=APIC_URL, user=APIC_USER, pwd=APIC_PASS, verify=VERIFY_TLS):
        self.url = url
        self.user = user
        self.pwd = pwd
        self.verify = verify
        self.session = requests.Session()
        self.cookie = None

    def login(self):
        auth_url = f"{self.url}/api/aaaLogin.json"
        payload = {"aaaUser": {"attributes": {"name": self.user, "pwd": self.pwd}}}
        r = self.session.post(auth_url, json=payload, verify=self.verify, timeout=30)
        r.raise_for_status()
        self.cookie = r.cookies.get("APIC-cookie")
        if not self.cookie:
            raise RuntimeError("No se recibió APIC-cookie al autenticar.")
        return True

    def ensure_login(self):
        if not self.cookie:
            self.login()

    def _post_mo(self, dn: str, body: dict):
        dn_enc = quote(dn, safe="")
        url = f"{self.url}/api/node/mo/{dn_enc}.json"
        r = self.session.post(url, json=body, verify=self.verify, timeout=30)
        if r.status_code >= 400:
            try:
                details = r.json()
            except Exception:
                details = r.text
            raise RuntimeError(f"Fallo POST {url}: {details}")
        return r.json() if r.text else {}

    def get(self, class_name: str):
        self.ensure_login()
        url = f"{self.url}/api/class/{class_name}.json"
        r = self.session.get(url, verify=self.verify, timeout=30)
        r.raise_for_status()
        return r.json()

    def create_bd(self, tenant: str, bd: str, vrf: str, subnet_cidr: str):
        self.ensure_login()
        dn = f"uni/tn-{tenant}/BD-{bd}"
        body = {
            "fvBD": {
                "attributes": {"dn": dn, "name": bd, "arpFlood": "no", "unicastRoute": "yes",
                               "unkMacUcastAct": "proxy", "unkMcastAct": "flood", "multiDstPktAct": "bd-flood"},
                "children": [
                    {"fvRsCtx": {"attributes": {"tnFvCtxName": vrf}}},
                    {"fvSubnet": {"attributes": {"ip": subnet_cidr}}}
                ]
            }
        }
        return self._post_mo(dn, body)

    def delete_bd(self, tenant: str, bd: str):
        self.ensure_login()
        dn = f"uni/tn-{tenant}/BD-{bd}"
        body = {"fvBD": {"attributes": {"dn": dn, "status": "deleted"}}}
        return self._post_mo(dn, body)

    def create_epg(self, tenant: str, ap: str, epg: str, bd: str):
        self.ensure_login()
        dn = f"uni/tn-{tenant}/ap-{ap}/epg-{epg}"
        body = {"fvAEPg": {"attributes": {"dn": dn, "name": epg},
                           "children": [{"fvRsBd": {"attributes": {"tnFvBDName": bd}}}]}}
        return self._post_mo(dn, body)

    def delete_epg(self, tenant: str, ap: str, epg: str):
        self.ensure_login()
        dn = f"uni/tn-{tenant}/ap-{ap}/epg-{epg}"
        body = {"fvAEPg": {"attributes": {"dn": dn, "status": "deleted"}}}
        return self._post_mo(dn, body)
