#!/usr/bin/env python3
"""
Setup script for Gmail Automation Suite
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="gmail-automation-suite",
    version="1.0.0",
    author="Gmail Automation Suite Contributors",
    description="A collection of Python scripts to automate Gmail tasks for real estate professionals",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/AutoOpenHouse",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Communications :: Email",
        "Topic :: Office/Business",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "gmail-auto-reply=gmail_auto_reply:main",
            "gmail-cleanup=gmail_cleanup:main",
            "gmail-mark-read=mark_all_read:main",
        ],
    },
    keywords="gmail automation email real-estate property management",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/AutoOpenHouse/issues",
        "Source": "https://github.com/yourusername/AutoOpenHouse",
        "Documentation": "https://github.com/yourusername/AutoOpenHouse/blob/main/README.md",
    },
)
