# Generating relationships from the `description` field of `relationship` objects

Some relationships are only described in the `description` field of STIX 2 `relationship` objects.

For example, consider the relationships that exist between VAPOR PANDA [(G1060)](https://attack.mitre.org/groups/G1060) and [ARTEX](https://github.com/baarai/artex) ([S9069](https://attack.mitre.org/software/S9069)).

While there are no `relationship` objects linking VAPOR PANDA and ARTEX, ARTEX is mentioned in the `description` field of several `relationship` objects between VAPOR PANDA and ATT&CK techniques.

![VAPOR PANDA](images/vapor-panda-mitre-attack-enterprise.png)

We can use this information to generate relationships between VAPOR PANDA and ARTEX.

Consider the following relationship between VAPOR PANDA and Credentials from Password Stores ([T1555](https://attack.mitre.org/techniques/T1555)):

[`relationship--c35fdbcf-7565-4598-8042-b797175aa51d`](stix2-objects/mitre-attack-enterprise/relationship--c35fdbcf-7565-4598-8042-b797175aa51d.json):

```json
{
    "type": "relationship",
    "id": "relationship--c35fdbcf-7565-4598-8042-b797175aa51d",
    ...
    "external_references": [
        {
            "source_name": "CrowdStrike_VAPORPANDA_Oct2026",
            "description": "Counter Adversary Operations. (2026, October 29). VAPOR PANDA Uses AI-Driven ARTEX to Scale a Global Espionage Campaign. Retrieved December 2, 2026.",
            "url": "https://www.crowdstrike.com/en-us/blog/vapor-panda-uses-artex-to-scale-global-campaign/"
        }
    ],
    ...
    "description": "[VAPOR PANDA](https://attack.mitre.org/groups/G1060) has used [ARTEX](https://attack.mitre.org/software/S9069) agents to read Local Administrator Password Solution (LAPS) passwords.(Citation: CrowdStrike_VAPORPANDA_Oct2026)",
    "relationship_type": "uses",
    "source_ref": "intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c",
    "target_ref": "attack-pattern--3fc9b85a-2862-4363-a64d-d692e3ffbee0",
    ...
}
```

[`intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c`](stix2-objects/mitre-attack-enterprise/intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c.json):

```json
{
    "type": "intrusion-set",
    "id": "intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c",
    ...
    "external_references": [
        {
            "source_name": "mitre-attack",
            "url": "https://attack.mitre.org/groups/G1060",
            "external_id": "G1060"
        },
        {
            "source_name": "CrowdStrike_VAPORPANDANew_Dec2026",
            "description": " Counter Adversary Operations. (2026, December 10). New Details Emerge on VAPOR PANDA’s Ongoing Global ARTEX Campaign. Retrieved December 10, 2026.",
            "url": "https://www.crowdstrike.com/en-us/blog/new-details-vapor-panda-global-artex-campaign/"
        },
        {
            "source_name": "CrowdStrike_VAPORPANDA_Oct2026",
            "description": "Counter Adversary Operations. (2026, October 29). VAPOR PANDA Uses AI-Driven ARTEX to Scale a Global Espionage Campaign. Retrieved December 2, 2026.",
            "url": "https://www.crowdstrike.com/en-us/blog/vapor-panda-uses-artex-to-scale-global-campaign/"
        }
    ],
    ...
    "name": "VAPOR PANDA",
    "aliases": [
        "VAPOR PANDA"
    ],
    ...
}
```

[`attack-pattern--3fc9b85a-2862-4363-a64d-d692e3ffbee0`](stix2-objects/mitre-attack-enterprise/attack-pattern--3fc9b85a-2862-4363-a64d-d692e3ffbee0.json):

```json
{
    "type": "attack-pattern",
    "id": "attack-pattern--3fc9b85a-2862-4363-a64d-d692e3ffbee0",
    ...
    "external_references": [
        {
            "source_name": "mitre-attack",
            "url": "https://attack.mitre.org/techniques/T1555",
            "external_id": "T1555"
        },
        {
            "source_name": "F-Secure The Dukes",
            "description": "F-Secure Labs. (2015, September 17). The Dukes: 7 years of Russian cyberespionage. Retrieved December 10, 2015.",
            "url": "https://www.f-secure.com/documents/996508/1030745/dukes_whitepaper.pdf"
        }
    ],
    ...
    "name": "Credentials from Password Stores",
    "kill_chain_phases": [
        {
            "kill_chain_name": "mitre-attack",
            "phase_name": "credential-access"
        }
    ]
}
```

We have the following relationship:

- `intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c` `uses` `attack-pattern--3fc9b85a-2862-4363-a64d-d692e3ffbee0`
- `G1060` `uses` `T1555`
- `VAPOR PANDA` `uses` `Credentials from Password Stores`

With the following description:

```
[VAPOR PANDA](https://attack.mitre.org/groups/G1060) has used [ARTEX](https://attack.mitre.org/software/S9069) agents to read Local Administrator Password Solution (LAPS) passwords.(Citation: CrowdStrike_VAPORPANDA_Oct2026)
```

Therefore we could generate the following relationship:

- `intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c` `related-to` `tool--707e2275-5f53-43ad-ae23-497043469ff2`
- `G1060` `related-to` `S9069`
- `VAPOR PANDA` `related-to` `ARTEX`

[`relationship--35bdea9d-01ff-5b54-ba16-c8dfca679108`](stix2-objects/mitre-attack-enterprise-generated/relationship--35bdea9d-01ff-5b54-ba16-c8dfca679108.json):

```json
{
    "type": "relationship",
    "spec_version": "2.1",
    "id": "relationship--35bdea9d-01ff-5b54-ba16-c8dfca679108",
    "created_by_ref": "identity--a7468140-938f-42a5-8bbe-4f467d99319c",
    "created": "2026-12-18T19:27:27.683Z",
    "modified": "2026-12-22T03:53:09.580Z",
    "relationship_type": "related-to",
    "description": "Generated from 1 relationship between 1 intrusion-set object, 1 attack-pattern object, and 1 tool object.",
    "source_ref": "intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c",
    "target_ref": "tool--707e2275-5f53-43ad-ae23-497043469ff2",
    "labels": [
        "generated"
    ],
    "external_references": [
        {
            "source_name": "CrowdStrike_VAPORPANDA_Oct2026",
            "description": "Counter Adversary Operations. (2026, October 29). VAPOR PANDA Uses AI-Driven ARTEX to Scale a Global Espionage Campaign. Retrieved December 2, 2026.",
            "url": "https://www.crowdstrike.com/en-us/blog/vapor-panda-uses-artex-to-scale-global-campaign/"
        }
    ],
    "object_marking_refs": [
        "marking-definition--fa42a846-8d90-4e51-bc29-71d5b4802168"
    ],
    "extensions": {
        "extension-definition--6dd4b52f-2b61-4c3d-9c11-dcf62ac80f42": {
            "extension_type": "property-extension",
            "evidence_refs": [
                "relationship--c35fdbcf-7565-4598-8042-b797175aa51d"
            ]
        }
    }
}
```

Where [`extension-definition--6dd4b52f-2b61-4c3d-9c11-dcf62ac80f42`](stix2-objects/stix2graph/extension-definition--6dd4b52f-2b61-4c3d-9c11-dcf62ac80f42.json) is a STIX 2.1 extension definition for linking generated STIX 2 objects to the objects that they are based on:

```json
{
    "type": "extension-definition",
    "spec_version": "2.1",
    "id": "extension-definition--6dd4b52f-2b61-4c3d-9c11-dcf62ac80f42",
    "created_by_ref": "identity--a7468140-938f-42a5-8bbe-4f467d99319c",
    "created": "2026-12-29T00:00:00.000Z",
    "modified": "2026-12-29T00:00:00.000Z",
    "name": "stix2graph evidence",
    "description": "Links generated STIX 2 objects to the objects that they are based on.",
    "schema": "Adds one required property: `evidence_refs` (list of type identifier), which contains the IDs of the STIX 2 objects that the generated object is based on.",
    "version": "1.0.0",
    "extension_types": [
        "property-extension"
    ]
}
```

To generate a STIX 2 bundle containing only the generated `relationship` objects, and the `identity` and `extension-definition` objects that they reference:

```sh
attack=~/src/mitre-attack/attack-stix-data/enterprise-attack/enterprise-attack.json
generated=workspace/generated-objects.json

mkdir -p workspace
stix2graph stix generate-relationships \
    -i $attack \
    -o $generated \
    --generated-objects-only
```

```json
{
    "type": "bundle",
    "id": "bundle--b7bc3eba-7040-4ca3-a8bf-baa8c9e1256b",
    "objects": [
        {
            "type": "identity",
            "spec_version": "2.1",
            "id": "identity--a7468140-938f-42a5-8bbe-4f467d99319c",
            "created": "2026-12-29T00:00:00.000Z",
            "modified": "2026-12-29T00:00:00.000Z",
            "name": "stix2graph",
            "description": "Open-source tool for converting STIX 2 bundles into directed graphs.",
            "identity_class": "system"
        },
        {
            "type": "extension-definition",
            "spec_version": "2.1",
            "id": "extension-definition--6dd4b52f-2b61-4c3d-9c11-dcf62ac80f42",
            "created_by_ref": "identity--a7468140-938f-42a5-8bbe-4f467d99319c",
            "created": "2026-12-29T00:00:00.000Z",
            "modified": "2026-12-29T00:00:00.000Z",
            "name": "stix2graph evidence",
            "description": "Links generated STIX 2 objects to the objects that they are based on.",
            "schema": "Adds one required property: `evidence_refs` (list of type identifier), which contains the IDs of the STIX 2 objects that the generated object is based on.",
            "version": "1.0.0",
            "extension_types": [
                "property-extension"
            ]
        },
        {
            "type": "relationship",
            "spec_version": "2.1",
            "id": "relationship--35bdea9d-01ff-5b54-ba16-c8dfca679108",
            "created_by_ref": "identity--a7468140-938f-42a5-8bbe-4f467d99319c",
            "created": "2026-12-18T19:19:45.324Z",
            "modified": "2026-12-22T04:18:14.295Z",
            "relationship_type": "related-to",
            "description": "Generated from 17 relationships between 1 intrusion-set object, 17 attack-pattern objects, and 1 tool object.",
            "source_ref": "intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c",
            "target_ref": "tool--707e2275-5f53-43ad-ae23-497043469ff2",
            "labels": [
                "generated"
            ],
            "external_references": [
                {
                    "source_name": "CrowdStrike_VAPORPANDANew_Dec2026",
                    "description": " Counter Adversary Operations. (2026, December 10). New Details Emerge on VAPOR PANDA’s Ongoing Global ARTEX Campaign. Retrieved December 10, 2026.",
                    "url": "https://www.crowdstrike.com/en-us/blog/new-details-vapor-panda-global-artex-campaign/"
                },
                {
                    "source_name": "CrowdStrike_VAPORPANDA_Oct2026",
                    "description": "Counter Adversary Operations. (2026, October 29). VAPOR PANDA Uses AI-Driven ARTEX to Scale a Global Espionage Campaign. Retrieved December 2, 2026.",
                    "url": "https://www.crowdstrike.com/en-us/blog/vapor-panda-uses-artex-to-scale-global-campaign/"
                }
            ],
            "object_marking_refs": [
                "marking-definition--fa42a846-8d90-4e51-bc29-71d5b4802168"
            ],
            "extensions": {
                "extension-definition--6dd4b52f-2b61-4c3d-9c11-dcf62ac80f42": {
                    "extension_type": "property-extension",
                    "evidence_refs": [
                        "relationship--059e58bd-4435-4876-8eca-090281865b14",
                        "relationship--1194c303-f9d8-4158-8586-87caedef17a7",
                        "relationship--32756cbd-d37c-49a1-88e5-b3a2c2452387",
                        "relationship--6d3fc211-2535-4c4d-a6d7-6bed8ba93910",
                        "relationship--7d26e25e-d93b-4fe4-ae51-67c17df343e0",
                        "relationship--7e40bf07-94fd-4c11-bc94-f45bbb4100ce",
                        "relationship--aa60e37e-bd5e-4715-b650-f1e70bb65dc2",
                        "relationship--acb1c97e-3406-4f14-8ef6-7978988a49b7",
                        "relationship--aeb05192-fecb-4eec-b13e-6fd9f7a44171",
                        "relationship--b2d42702-ef71-4b4d-ac75-e0fe884a447a",
                        "relationship--bb0c03c8-379b-4b3b-8857-4d20c098b102",
                        "relationship--c35fdbcf-7565-4598-8042-b797175aa51d",
                        "relationship--c37dd220-b147-47fa-a151-c4aa0da30a9c",
                        "relationship--c4346dcf-8328-460a-b24e-72e2626b8463",
                        "relationship--c803292c-4e25-4309-996d-22c7de49f85a",
                        "relationship--cbe29376-a7af-46ce-9c51-8f00d7644c0c",
                        "relationship--cd812d64-68a2-4648-9087-1bba0600fc2c"
                    ]
                }
            }
        }
...
```

To generate a STIX 2 bundle containing the generated `relationship` objects and any objects that they reference:

```sh
attack=~/src/mitre-attack/attack-stix-data/enterprise-attack/enterprise-attack.json
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/generated-data/mitre-attack-enterprise
stix2graph stix generate-relationships -i $attack -o $generated
```

To draw the generated relationships:

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw \
    -i $generated \
    -o docs/images/mitre-attack-enterprise/generated/vapor-panda-to-artex.png \
    -f "labels = generated" \
    -f "source_ref in intrusion-set--bd221618-63ec-48b4-b9fd-b7515e4b1b5c, tool--707e2275-5f53-43ad-ae23-497043469ff2" \
    --generated-edge-color forestgreen
```

![Generated relationships between VAPOR PANDA, ARTEX, certutil, and Tasklist](images/mitre-attack-enterprise/generated/vapor-panda-to-artex.png)
