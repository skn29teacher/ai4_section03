from moto import mock_aws
from mock_ec2 import client, launch, lookup


@mock_aws
def main():
    ec2 = client()
    instance_id = launch(ec2)
    before = lookup(ec2, instance_id)
    tags = {t["Key"]: t["Value"] for t in before["Tags"]}
    if tags.get("Lab") != "day51" or tags.get("Name") != "day51-review":
        raise ValueError("실습 대상 불일치")
    print("Moto 종료 전", before["State"]["Name"])
    ec2.terminate_instances(InstanceIds=[instance_id])
    after = lookup(ec2, instance_id)
    print("Moto 종료 후", after["State"]["Name"])
    assert after["State"]["Name"] == "terminated"


if __name__ == "__main__":
    main()
