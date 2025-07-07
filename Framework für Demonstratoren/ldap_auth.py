import os
import ssl
from ldap3 import Server, Connection, ALL, Tls, SUBTREE
from dotenv import load_dotenv

# Zusätzliche Konstante für User-DN
USER_DN_SUFFIX = "ou=idmusers,dc=login,dc=htw-berlin,dc=de"

def authenticate_ldap_user(username: str, password: str):
    # .env-Datei laden
    load_dotenv()

    LDAP_SERVER = os.getenv("LDAP_SERVER")
    LDAP_BASE_DN = os.getenv("LDAP_BASE_DN")

    if LDAP_SERVER is None or LDAP_BASE_DN is None:
        raise ValueError("LDAP_SERVER and LDAP_BASE_DN must be set in the .env file")

    # Debug-Ausgaben
    print(f"[DEBUG] LDAP_SERVER: {LDAP_SERVER}")
    print(f"[DEBUG] LDAP_BASE_DN: {LDAP_BASE_DN}")

    # Nur HTW-Studierende zulassen
    if not username.startswith("s"):
        return None, "Nur HTW-Studierende dürfen sich anmelden."

    try:
        # TLS-Konfiguration (ohne Zertifikatsprüfung)
        tls_config = Tls(validate=ssl.CERT_NONE)
        print(f"[DEBUG] Verbinde zu Server: {LDAP_SERVER} als cn={username},{USER_DN_SUFFIX}")
        server = Server(LDAP_SERVER, port=636, use_ssl=True, get_info=ALL, tls=tls_config)
        # User-DN nach HTW-Vorgabe
        full_user = f"cn={username},{USER_DN_SUFFIX}"

        # Verbindung aufbauen
        conn = Connection(server, user=full_user, password=password, auto_bind=True)

        # Nach Benutzer suchen
        conn.search(
            search_base=LDAP_BASE_DN,
            search_filter=f"(cn={username})",
            search_scope=SUBTREE,
            attributes=["cn", "displayName", "mail", "sAMAccountName"]
        )

        if conn.entries:
            entry = conn.entries[0]
            return {
                "username": entry.sAMAccountName.value if hasattr(entry, 'sAMAccountName') else entry.cn.value,
                "full_name": entry.displayName.value if hasattr(entry, 'displayName') else entry.cn.value,
                "email": entry.mail.value if hasattr(entry, 'mail') else ""
            }, None
        else:
            return None, "Benutzer im LDAP nicht gefunden."

    except Exception as e:
        print(f"[DEBUG] Exception: {e}")
        return None, f"Login fehlgeschlagen: {str(e)}" 