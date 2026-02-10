#!/bin/bash


if [ ! -d graalpy-utils ]; then
  echo "graalpy-utils does not exist. Please run './clone.sh' first."
  exit 1
else
  declare -a graalpy_subdirs=("graalpython" "graalpython-jvm" "graalpython-manual" "graal" "mx")
  cd graalpy-utils
  for d in "${graalpy_subdirs[@]}"; do
    if [ ! -d "$d" ]; then
      echo "$d does not exist. Please run './clone.sh' first."
      exit 1
    fi
  done
  cd ..
fi

if [ ! -d pyperformance ]; then
  echo "pyperformance does not exist. Please run './clone.sh' first."
  exit 1
fi

declare -a graalpy_subdirs_basic=("graalpython" "graal" "mx")
cd graalpy-utils
for d in "${graalpy_subdirs_basic[@]}"; do
  echo "Updating: $d"
  git pull
done

cd ..

cd pyperformance
echo "Updating: pyperformance"
git pull
