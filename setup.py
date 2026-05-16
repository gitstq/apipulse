#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
APIPulse - Lightweight Terminal HTTP API Testing & Debugging Engine
"""

from setuptools import setup, find_packages
import os

here = os.path.abspath(os.path.dirname(__file__))

with open(os.path.join(here, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='apipulse',
    version='1.0.0',
    description='Lightweight Terminal HTTP API Testing & Debugging Engine',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='APIPulse Team',
    author_email='apipulse@example.com',
    url='https://github.com/gitstq/apipulse',
    py_modules=['apipulse'],
    entry_points={
        'console_scripts': [
            'apipulse=apipulse:main',
            'ap=apipulse:main',
        ],
    },
    python_requires='>=3.7',
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Environment :: Console',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Internet :: WWW/HTTP',
        'Topic :: Software Development :: Testing',
        'Topic :: Utilities',
    ],
    keywords='http api testing cli rest client curl postman',
    project_urls={
        'Bug Reports': 'https://github.com/gitstq/apipulse/issues',
        'Source': 'https://github.com/gitstq/apipulse',
    },
)
