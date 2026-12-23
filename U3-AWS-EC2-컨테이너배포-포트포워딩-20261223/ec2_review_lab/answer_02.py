from moto import mock_aws
from mock_ec2 import client, launch, lookup


@mock_aws
def main():
    ec2 = client()
    instance_id = launch(ec2)
    for value in ("day51", "day50"):
        data = ec2.describe_instances(Filters=[{"Name": "tag:Lab", "Values": [value]}])
        ids = [i["InstanceId"] for group in data["Reservations"] for i in group["Instances"]]
        print("Lab", value, "조회", len(ids), "대상 일치", ids == [instance_id])
        assert ids == ([instance_id] if value == "day51" else [])
    assert lookup(ec2, instance_id)["InstanceType"] == "t3.micro"


if __name__ == "__main__":
    main()
