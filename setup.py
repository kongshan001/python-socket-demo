from setuptools import setup, find_packages

setup(
    name="socket-demo",
    version="1.0.0",
    description="Python Socket 前后端分离架构 Demo",
    author="Socket Demo Team",
    python_requires=">=3.8",
    packages=find_packages(exclude=["tests*", "docs*"]),
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "socket-server=server.socket_server:main",
            "socket-client=client.socket_client:main",
        ]
    },
)
