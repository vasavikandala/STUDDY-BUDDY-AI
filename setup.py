from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="STUDDY BUDDY AI",
    version="0.1",
    author="Vasavi",
    packages=find_packages(),
    install_requires=requirements,
)