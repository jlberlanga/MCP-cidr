# server.py
# Version: 1.0.5

from mcp.server.fastmcp import FastMCP
import ipaddress

mcp = FastMCP("tf-ip-tools")

@mcp.tool()
def cidrsubnet(base_cidr: str, newbits: int, netnum: int) -> str:
    base = ipaddress.ip_network(base_cidr, strict=False)
    new_prefix = base.prefixlen + newbits

    if new_prefix > base.max_prefixlen:
        raise ValueError("prefix too large")

    subnets = base.subnets(new_prefix=new_prefix)
    for i, subnet in enumerate(subnets):
        if i == netnum:
            return str(subnet)

    raise ValueError("netnum out of range")


@mcp.tool()
def cidrsubnet_params(base_cidr: str, target_ip: str) -> dict:
    """
    Inverse Terraform cidrsubnet.
    Works for IPv4 and IPv6.
    """
    base = ipaddress.ip_network(base_cidr, strict=False)
    
    try:
        # Try to parse as a network first (handles existing CIDR inputs)
        target = ipaddress.ip_network(target_ip, strict=False)
    except ValueError:
        # Fallback for single IP strings without mask
        target = ipaddress.ip_network(target_ip)

    if target.version != base.version:
        raise ValueError("IP version mismatch")

    # Check if target is fully contained in base
    if not target.subnet_of(base):
        raise ValueError("target_ip not inside base_cidr")

    # Calculate newbits directly from prefix length difference
    newbits = target.prefixlen - base.prefixlen
    if newbits < 0:
         raise ValueError("target prefix is larger than base prefix (i.e. target is a supernet of base)")

    # Calculate netnum
    # Both are integers (int representation of the network address)
    offset = int(target.network_address) - int(base.network_address)
    
    # Size of the target subnet in addresses
    # (or 1 << (max_prefixlen - target.prefixlen))
    block_size = int(target.num_addresses)
    
    # netnum is strictly the index of this subnet within the base
    netnum = offset // block_size

    return {
        "newbits": int(newbits),
        "netnum": int(netnum),
        "cidr": str(target),
        "ip_version": base.version
    }


if __name__ == "__main__":
    mcp.run()
