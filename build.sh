#!/bin/bash

cd graalpy-utils/graalpython
JAVA_HOME=/home/michal/.mx/jdks/labsjdk-ce-latest-jvmci-25.1-b14_amd64 mx -v --env native-ce build --force-javac

cd ../graalpython-manual
JAVA_HOME=/home/michal/.mx/jdks/labsjdk-ce-latest-jvmci-25.1-b14_amd64 BYTECODE_DSL_INTERPRETER=false mx -v --env native-ce build --force-javac

cd ../graalpython-jvm
JAVA_HOME=/home/michal/.mx/jdks/labsjdk-ce-latest-jvmci-25.1-b14_amd64 mx -v --env jvm-ce build --force-javac
