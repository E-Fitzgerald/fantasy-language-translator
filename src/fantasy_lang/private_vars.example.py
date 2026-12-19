# Template for src/fantasy_lang/private_vars.py, which holds your AWS credentials for Polly.
#
# Copy this file to src/fantasy_lang/private_vars.py and fill in your own keys:
#     cp src/fantasy_lang/private_vars.example.py src/fantasy_lang/private_vars.py
#
# src/fantasy_lang/private_vars.py is listed in .gitignore, so it will not be committed.
# Never put real keys in this example file.


def getAWSAccessKeyId():
    return "YOUR_AWS_ACCESS_KEY_ID"


def getAWSSecret():
    return "YOUR_AWS_SECRET_ACCESS_KEY"
