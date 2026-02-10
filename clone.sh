#!/bin/bash

mkdir -p graalpy-utils
cd graalpy-utils
git clone https://github.com/oracle/graalpython.git graalpython
cp -r graalpython graalpython-manual
cp -r graalpython graalpython-jvm
git clone https://github.com/oracle/graal.git graal
git clone https://github.com/graalvm/mx.git mx
cd ..
git clone https://github.com/python/pyperformance.git pyperformance