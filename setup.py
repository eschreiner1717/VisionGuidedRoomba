from setuptools import find_packages, setup
import os
from glob import glob

package_name = "busch"

setup(
    name=package_name,
    version="0.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (os.path.join("share", package_name, "config"), glob("config/*.yaml")),
        (os.path.join("share", package_name, "models"), glob("model/*.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Evan Schreiner",
    maintainer_email="ecsdd3@umsystem.edu",
    description="Graduate Project for ECE 7340",
    license="TODO: License declaration",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "visual_features = busch.visual_features:main",
            "reactive_controller = busch.reactive_controller:main",
            "learned_controller = busch.learned_controller:main",
        ],
    },
)
