#!/usr/bin/env python3
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="repo2txt",
    version="1.0.0",
    author="Lorenzo Idate",
    description="Convert a repository into a single text file for analysis",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Idate96/repo2txt",
    py_modules=['repo2txt'],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Utilities",
    ],
    python_requires=">=3.6",
    entry_points={
        'console_scripts': [
            'repo2txt=repo2txt:main',
        ],
    },
    include_package_data=True,
    package_data={
        '': ['.repo2txt_ignore'],
    },
)