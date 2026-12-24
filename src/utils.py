import re

# Names that hosts-format lists define for the machine itself
local_names = {
    'localhost', 'localhost.localdomain', 'local', 'localdomain', 'broadcasthost',
    'ip6-localhost', 'ip6-loopback', 'ip6-localnet', 'ip6-mcastprefix',
    'ip6-allnodes', 'ip6-allrouters', 'ip6-allhosts', '0.0.0.0'
}

def is_local_name(domain):
    return domain in local_names or domain.endswith('.localhost')

def normalize_domain(domain):
    # Domains are case-insensitive and a trailing root dot is optional
    return domain.strip().rstrip('.').lower()

def is_valid_hostname(hostname):
    if hostname.endswith("."):
        # strip exactly one dot from the right, if present
        hostname = hostname[:-1]
    if len(hostname) > 253:
        return False

    labels = hostname.split(".")

    # the TLD must be not all-numeric
    if re.match(r"[0-9]+$", labels[-1]):
        return False

    # \w keeps the underscores and non-ASCII letters that real blocklists contain
    allowed = re.compile(r"(?!-)[\w-]{1,63}(?<!-)")
    return all(allowed.fullmatch(label) for label in labels)