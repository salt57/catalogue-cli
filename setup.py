from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="catalogue-cli",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A CLI tool for end-to-end data processing and cataloguing",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/catalogue-cli",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8,<3.13",
    entry_points={
        'console_scripts': [
            'catcli=catcli.cli:main',
        ],
    },
    install_requires=[
        "click>=8.0",
        "tqdm>=4.60",
        "GitPython>=3.1",
        "librosa>=0.9.0",
        "soundfile>=0.10.0",
        "webrtcvad>=2.0.10",
        "numpy>=1.21.0,<2.0",
    ],
    extras_require={
        "whisper": ["whisperx"],
        "inverse_norm": ["transformers>=4.0.0", "torch>=1.10.0"],
        "test": ["pytest>=6.0", "pytest-cov>=2.0"],
    },
)