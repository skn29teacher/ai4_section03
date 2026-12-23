from security_group import allowed, permission, MY_IP

ssh = permission(MY_IP)
cases = [
    ("내 IP만", [ssh], True),
    ("전체 공개", [permission("0.0.0.0/0")], False),
    ("다른 IP", [permission("203.0.113.11/32")], False),
    ("앱 포트 추가", [ssh, permission(MY_IP, 18550)], False),
    ("IPv6 전체 추가", [ssh | {"Ipv6Ranges": [{"CidrIpv6": "::/0"}]}], False),
]
for label, rules, expected in cases:
    print(label, allowed(rules))
    assert allowed(rules) == expected
