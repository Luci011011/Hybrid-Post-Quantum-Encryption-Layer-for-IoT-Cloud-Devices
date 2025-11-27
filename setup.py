from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="hybrid-pq-encryption",
    version="1.0.0",
    author="Luci011011",
    author_email="",
    description="Hybrid Post-Quantum Encryption Layer for IoT & Cloud Devices",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Luci011011/Hybrid-Post-Quantum-Encryption-Layer-for-IoT-Cloud-Devices",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Security :: Cryptography",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "pq-iot-client=iot_client.client:main",
            "pq-cloud-gateway=cloud_gateway.gateway:main",
        ],
    },
)

