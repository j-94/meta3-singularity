#!/bin/bash

echo "Initiating Network Ingestion..."

# Get 100 repos from j-94 using gh cli
repos=$(gh repo list j-94 --limit 100 --json name,description,url | jq -c '.[]')

while IFS= read -r repo; do
    name=$(echo "$repo" | jq -r '.name')
    description=$(echo "$repo" | jq -r '.description' | sed 's/[\"]/\\\"/g')
    
    echo "Analyzing: $name"
    
    # Send intelligence to N* interface
    curl -X POST http://127.0.0.1:8080/nstar/run \
         -H "Content-Type: application/json" \
         -d "{\"task\": \"Analyze Repo $name. Description: $description. Extract Semantics and update System Matrix.\"}"
    
    # Let the Network settle
    sleep 1
done <<< "$repos"

echo "Ingestion Complete"
