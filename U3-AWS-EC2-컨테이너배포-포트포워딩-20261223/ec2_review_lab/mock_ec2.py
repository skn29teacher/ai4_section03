import boto3
from moto import mock_aws

REGION = "ap-northeast-2"


def client():
    return boto3.client("ec2", region_name=REGION,
                        aws_access_key_id="testing", aws_secret_access_key="testing")


def launch(ec2):
    # Moto 안에서만 유효한 연습용 이미지와 인스턴스입니다.
    image = ec2.register_image(Name="day51-practice", Architecture="x86_64")["ImageId"]
    tags = [{"Key": "Name", "Value": "day51-review"}, {"Key": "Lab", "Value": "day51"}]
    result = ec2.run_instances(ImageId=image, InstanceType="t3.micro", MinCount=1, MaxCount=1,
                               TagSpecifications=[{"ResourceType": "instance", "Tags": tags}])
    return result["Instances"][0]["InstanceId"]


def lookup(ec2, instance_id):
    result = ec2.describe_instances(InstanceIds=[instance_id])
    return result["Reservations"][0]["Instances"][0]


@mock_aws
def main():
    ec2 = client()
    item = lookup(ec2, launch(ec2))
    print("Moto", REGION, item["InstanceType"], item["State"]["Name"])
    print("태그", sorted(t["Value"] for t in item["Tags"]))
    assert item["State"]["Name"] == "running"


if __name__ == "__main__":
    main()
