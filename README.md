# AWS Newsletter via E-Mail :mailbox:


![AWS E-Mail Newsletter Architecture Diagram](./AWSEmailNewsletter.drawio.png)

## Prerequisites :raising_hand:
* Python 3.13
* Active AWS credentials (for deployment only)
* pip
* [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-install.html)
* SES in production mode (see [here](https://docs.aws.amazon.com/ses/latest/dg/request-production-access.html))
* Verified Domains and/or E-Mail Id in SES (see [here](https://docs.aws.amazon.com/ses/latest/dg/creating-identities.html))


## Installation :construction_worker:
1. Install python modules:
```
pip install -r src/newsletter_email/requirements.txt -t src/newsletter_email/dependencies/python
```
2. Run SAM deployment:
````
sam deploy --parameter-overrides \
	EmailSender=andrejmaya@googlemail.com \
	"EmailWhitelistPattern=(^[a-zA-Z0-9_.+-]+@simplesurance\.(de|it|com|eu)$)" \
	"MailFrequency=rate(7\ days)" \
	CutoffDays=7 \
	OpsEmailid=andrejmaya@googlemail.com \
--capabilities CAPABILITY_NAMED_IAM \
--guided
````

See these example values for SAM:
```
	Stack Name [sam-app]: aws-newsletter
	AWS Region [eu-central-1]:
	Confirm changes before deploy [y/N]: N
	Allow SAM CLI IAM role creation [Y/n]: Y
	Disable rollback [y/N]: N
	NewsletterSubscribersFunction may not have authorization defined, Is this okay? [y/N]: y
	Save arguments to configuration file [Y/n]: Y
	SAM configuration file [samconfig.toml]: <ENTER>
	SAM configuration environment [default]: <ENTER>
```

## GitHub OIDC configuration

After the first `sam deploy` (using existing AWS credentials), get the role name from the stack
output and configure the GitHub repository:
```sh
AWS_REGION=us-east-1
AWS_OIDC_ROLE=$(aws cloudformation describe-stacks --stack-name aws-newsletter --region $AWS_REGION --query "Stacks[0].Outputs[?OutputKey=='GitHubActionsDeployRoleName'].OutputValue | [0]" --output text)
gh secret set ROLE_NAME --repo andrejmaya/aws-email-newsletter --body $AWS_OIDC_ROLE
gh secret set AWS_ACCOUNT_ID --repo andrejmaya/aws-email-newsletter --body <AWS_ACCOUNT_ID>
gh variable set AWS_REGION --repo andrejmaya/aws-email-newsletter --body $AWS_REGION
gh variable set SAMCONFIG_TOML --repo andrejmaya/aws-email-newsletter < samconfig.toml
```

## Test locally
First of all you need to set `export LOCAL_TEST=true`.

Then create a virtual env and run the newsletter.py
```
python3 -m venv /tmp/python_venv
. /tmp/python_venv/bin/activate
pip install -r src/newsletter_email/requirements.txt
cd src/newsletter_email
python newsletter.py
```

## Usage :running:
Open the URL given in the output of the SAM deployment. Enjoy! :sunglasses: :star2: