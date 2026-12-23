from ipaddress import IPv4Network
from moto import mock_aws
from mock_ec2 import client

# 문서 예시용 주소입니다. 실습자 PC의 실제 주소가 아닙니다.
MY_IP = "203.0.113.10/32"


def permission(cidr, port=22):
    return {"IpProtocol": "tcp", "FromPort": port, "ToPort": port,
            "IpRanges": [{"CidrIp": cidr}]}


def allowed(rules, expected=MY_IP):
    if len(rules) != 1 or IPv4Network(expected).prefixlen != 32:
        return False
    rule = rules[0]
    sources = [r["CidrIp"] for r in rule.get("IpRanges", [])]
    other = any(rule.get(k) for k in ("Ipv6Ranges", "UserIdGroupPairs", "PrefixListIds"))
    return (rule.get("IpProtocol") == "tcp" and rule.get("FromPort") == 22
            and rule.get("ToPort") == 22 and sources == [expected] and not other)


@mock_aws
def main():
    ec2 = client()
    vpc = ec2.create_vpc(CidrBlock="10.51.0.0/16")["Vpc"]["VpcId"]
    group = ec2.create_security_group(GroupName="day51-ssh", Description="Lab SSH", VpcId=vpc)
    gid = group["GroupId"]
    ec2.authorize_security_group_ingress(GroupId=gid, IpPermissions=[permission(MY_IP)])
    rules = ec2.describe_security_groups(GroupIds=[gid])["SecurityGroups"][0]["IpPermissions"]
    assert allowed(rules)
    print("Moto 인바운드", len(rules), "개 | TCP 22 |", MY_IP, "| PASS")


if __name__ == "__main__":
    main()
