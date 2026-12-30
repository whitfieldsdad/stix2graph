# Generated relationships

> The following commands use the bundle created by [`stix2graph stix generate-relationships`](generating-relationships-from-relationship-descriptions.md), and should be run from the root of the repository.


## Relationships by type

| Source | Target |
| --- | --- |
| campaign | intrusion-set |
| campaign | malware |
| campaign | tool |
| course-of-action | attack-pattern |
| course-of-action | tool |
| intrusion-set | attack-pattern |
| intrusion-set | intrusion-set |
| intrusion-set | malware |
| intrusion-set | tool |
| malware | attack-pattern |
| malware | intrusion-set |
| malware | malware |
| malware | tool |
| tool | attack-pattern |
| tool | malware |
| tool | tool |

### campaign to intrusion-set

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/campaigns-to-intrusion-sets.png \
    -f "labels = generated" \
    -f "source_ref contains campaign--" \
    -f "target_ref contains intrusion-set--"
```

![Generated relationships from campaigns to intrusion-sets](images/mitre-attack-enterprise/generated/campaigns-to-intrusion-sets.png)

### campaign to malware

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/campaigns-to-malware.png \
    -f "labels = generated" \
    -f "source_ref contains campaign--" \
    -f "target_ref contains malware--"
```

![Generated relationships from campaigns to malware](images/mitre-attack-enterprise/generated/campaigns-to-malware.png)

### campaign to tool

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/campaigns-to-tools.png \
    -f "labels = generated" \
    -f "source_ref contains campaign--" \
    -f "target_ref contains tool--"
```

![Generated relationships from campaigns to tools](images/mitre-attack-enterprise/generated/campaigns-to-tools.png)

### course-of-action to attack-pattern

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/courses-of-action-to-attack-patterns.png \
    -f "labels = generated" \
    -f "source_ref contains course-of-action--" \
    -f "target_ref contains attack-pattern--"
```

![Generated relationships from courses-of-action to attack-patterns](images/mitre-attack-enterprise/generated/courses-of-action-to-attack-patterns.png)

### course-of-action to tool

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/courses-of-action-to-tools.png \
    -f "labels = generated" \
    -f "source_ref contains course-of-action--" \
    -f "target_ref contains tool--"
```

![Generated relationships from courses-of-action to tools](images/mitre-attack-enterprise/generated/courses-of-action-to-tools.png)

### intrusion-set to attack-pattern

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/intrusion-sets-to-attack-patterns.png \
    -f "labels = generated" \
    -f "source_ref contains intrusion-set--" \
    -f "target_ref contains attack-pattern--"
```

![Generated relationships from intrusion-sets to attack-patterns](images/mitre-attack-enterprise/generated/intrusion-sets-to-attack-patterns.png)

### intrusion-set to intrusion-set

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/intrusion-sets-to-intrusion-sets.png \
    -f "labels = generated" \
    -f "source_ref contains intrusion-set--" \
    -f "target_ref contains intrusion-set--"
```

![Generated relationships from intrusion-sets to intrusion-sets](images/mitre-attack-enterprise/generated/intrusion-sets-to-intrusion-sets.png)

### intrusion-set to malware

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/intrusion-sets-to-malware.png \
    -f "labels = generated" \
    -f "source_ref contains intrusion-set--" \
    -f "target_ref contains malware--"
```

![Generated relationships from intrusion-sets to malware](images/mitre-attack-enterprise/generated/intrusion-sets-to-malware.png)

### intrusion-set to tool

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/intrusion-sets-to-tools.png \
    -f "labels = generated" \
    -f "source_ref contains intrusion-set--" \
    -f "target_ref contains tool--"
```

![Generated relationships from intrusion-sets to tools](images/mitre-attack-enterprise/generated/intrusion-sets-to-tools.png)

### malware to attack-pattern

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/malware-to-attack-patterns.png \
    -f "labels = generated" \
    -f "source_ref contains malware--" \
    -f "target_ref contains attack-pattern--"
```

![Generated relationships from malware to attack-patterns](images/mitre-attack-enterprise/generated/malware-to-attack-patterns.png)

### malware to intrusion-set

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/malware-to-intrusion-sets.png \
    -f "labels = generated" \
    -f "source_ref contains malware--" \
    -f "target_ref contains intrusion-set--"
```

![Generated relationships from malware to intrusion-sets](images/mitre-attack-enterprise/generated/malware-to-intrusion-sets.png)

### malware to malware

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/malware-to-malware.png \
    -f "labels = generated" \
    -f "source_ref contains malware--" \
    -f "target_ref contains malware--"
```

![Generated relationships from malware to malware](images/mitre-attack-enterprise/generated/malware-to-malware.png)

### malware to tool

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/malware-to-tools.png \
    -f "labels = generated" \
    -f "source_ref contains malware--" \
    -f "target_ref contains tool--"
```

[View image](images/mitre-attack-enterprise/generated/malware-to-tools.png) (4 MB)

### tool to attack-pattern

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/tools-to-attack-patterns.png \
    -f "labels = generated" \
    -f "source_ref contains tool--" \
    -f "target_ref contains attack-pattern--"
```

![Generated relationships from tools to attack-patterns](images/mitre-attack-enterprise/generated/tools-to-attack-patterns.png)

### tool to malware

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/tools-to-malware.png \
    -f "labels = generated" \
    -f "source_ref contains tool--" \
    -f "target_ref contains malware--"
```

![Generated relationships from tools to malware](images/mitre-attack-enterprise/generated/tools-to-malware.png)

### tool to tool

```sh
generated=docs/generated-data/mitre-attack-enterprise/generated-relationships.json

mkdir -p docs/images/mitre-attack-enterprise/generated
stix2graph graph draw -i $generated -o docs/images/mitre-attack-enterprise/generated/tools-to-tools.png \
    -f "labels = generated" \
    -f "source_ref contains tool--" \
    -f "target_ref contains tool--"
```

![Generated relationships from tools to tools](images/mitre-attack-enterprise/generated/tools-to-tools.png)
