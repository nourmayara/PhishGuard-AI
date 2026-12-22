import re
from urllib.parse import urlsplit

def extract_url_features(url):
    url = str(url).strip()
    normalized = url if '://' in url else 'http://' + url
    parts = urlsplit(normalized)
    host = (parts.hostname or '').lower()
    path = parts.path or ''
    # Caractéristiques lexicales seulement ; aucune requête réseau
    return {
        'url_length': len(url),
        'hostname_length': len(host),
        'path_length': len(path),
        'count_dots': url.count('.'),
        'count_hyphens': url.count('-'),
        'count_at': url.count('@'),
        'count_question': url.count('?'),
        'count_equal': url.count('='),
        'count_slash': url.count('/'),
        'count_digits': sum(ch.isdigit() for ch in url),
        'digit_ratio': sum(ch.isdigit() for ch in url) / max(len(url), 1),
        'count_subdomains_approx': max(host.count('.') - 1, 0),
        'has_ip_host': int(bool(re.fullmatch(r'(?:\d{1,3}\.){3}\d{1,3}', host))),
        'uses_https': int(parts.scheme.lower() == 'https'),
        'count_percent': url.count('%'),
        'count_ampersand': url.count('&'),
    }
