from setuptools import setup, find_packages

setup(
    name="pyCTT",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "pandas",
        "numpy",
        "pingouin",
        "scipy",
        "matplotlib"
    ],
    author="NTCU Psychometrics Team",
    description="A high-performance Python port of the R Classical Test Theory (CTT) package.",
    long_description_content_type="text/markdown",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Topic :: Scientific/Engineering :: Mathematics",
        "Intended Audience :: Science/Research",
    ],
    python_requires='>=3.8',
)
