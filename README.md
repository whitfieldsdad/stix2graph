# `stix2graph`

- Convert one or more STIX 2 bundles into one or more directed graphs
- Calculate the left diff, right diff, symmetric diff, intersection, and union of one or more STIX 2 bundles and/or directed graphs

## Examples (Python)

## Examples (command line)

### Visualizing relationships between objects

```bash
mitre_attack_enterprise="~/src/mitre-attack/attack-stix-data/enterprise-attack/enterprise-attack.json"

stix2graph graph draw -i "${mitre_attack_enterprise}" --name NotPetya -o docs/images/notpetya-relationships.png
```

![NotPetya relationships](docs/images/notpetya-relationships.png)

#### Using dataset indices

Dataset indices are JSON files. 

Each dataset needs a `name`, a `short_name`, and a `url` and/or `path`.

`example-datasets.json`:

```json
[
    {
        "name": "MITRE ATT&CK Enterprise",
        "short_name": "mitre-attack-enterprise",
        "url": "https://raw.githubusercontent.com/mitre-attack/attack-stix-data/refs/heads/master/enterprise-attack/enterprise-attack.json"
    },
    {
        "name": "MITRE CAPEC",
        "short_name": "mitre-capec",
        "url": "https://raw.githubusercontent.com/mitre/cti/refs/heads/master/capec/2.1/stix-capec.json"
    },
    {
        "name": "MITRE MBC",
        "short_name": "mitre-mbc",
        "url": "https://raw.githubusercontent.com/MBCProject/mbc-stix2.1/refs/heads/main/mbc/mbc.json"
    },
    {
        "name": "MITRE ATT&CK Enterprise (16.1) to CISA KEV",
        "short_name": "mitre-attack-enterprise-to-cisa-kev",
        "url": "https://ctid.mitre.org/mappings/data/kev/attack-16.1/kev-07.28.2025/enterprise/kev-07.28.2025_attack-16.1-enterprise_stix.json"
    }
]
```

To list objects from a STIX 2 bundle defined in a dataset index:

- `-i`: name or shortname of the input dataset (e.g. `MITRE ATT&CK Enterprise` or `mitre-attack-enterprise`)
- `-d`: path to the dataset index JSON file (e.g. `example-datasets.json`)

```bash
stix2graph stix list -d example-datasets.json -i mitre-attack-enterprise --output-type=stix2-objects --output-format=json --stix-filter 'type in malware, tool'
```

> If a dataset has a `path`, it's read from there. 
>
> If the file is missing, it's downloaded from the `url` and saved to that path.
>
> If a dataset only has a `url`, it's downloaded each time it's used, and isn't saved.
> 
> Relative paths are relative to the current directory.

### Extract CISA KEV from MITRE ATT&CK Enterprise to CISA KEV mappings

To extract CISA KEV from the [mappings](https://ctid.mitre.org/mappings/external/kev/) between MITRE ATT&CK Enterprise and CISA KEV we can create a new STIX 2 bundle containing only `vulnerability` objects.

```bash
stix2graph stix list \
    -i mitre-attack-enterprise-to-cisa-kev \
    -f 'type = vulnerability' \
    -o cisa-kev.json \
    --output-type=stix2-bundle \
    --recalculate-bundle-id
```
