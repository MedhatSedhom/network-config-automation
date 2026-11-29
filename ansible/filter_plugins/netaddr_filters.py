"""Expose the same IP filters the Python renderer uses, so templates work in Ansible."""
import ipaddress


def ip_only(v):
    return str(ipaddress.ip_interface(v).ip)


def netmask(v):
    return str(ipaddress.ip_interface(v).netmask)


def wildcard(v):
    return str(ipaddress.ip_interface(v).hostmask)


def network(v):
    return str(ipaddress.ip_interface(v).network.network_address)


class FilterModule:
    def filters(self):
        return {"ip_only": ip_only, "netmask": netmask, "wildcard": wildcard, "network": network}
