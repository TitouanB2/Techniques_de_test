# Installation et démonstration

Ce guide décrit le lancement local des deux services et une première
triangulation complète avec trois points afin de comprendre le parcours à suivre pour une triangulation.

## 1. Prérequis

- Python 3.10 ou plus récent ;
- `curl` ;
- un terminal ouvert à la racine du dépôt.

Vérifiez les outils disponibles :

```shell
python3 --version
curl --version
```

## 2. Installer les dépendances

Créez un environnement virtuel et installez les dépendances d'exécution :

```shell
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Gardez ce terminal actif ou exécutez `source .venv/bin/activate` dans chacun
des terminaux supplémentaires utilisés ci-dessous. Cette démonstration utilise
uniquement les dépendances de `requirements.txt` ; les dépendances de
`dev_requirements.txt` sont nécessaires pour les tests et les outils de
développement, pas pour lancer les services.

## 3. Démarrer les services

Ouvrez deux terminaux depuis la racine du dépôt. Activez l'environnement
virtuel dans les deux terminaux.

**Terminal 1 — PointSetManager**, qui reçoit et conserve temporairement le
PointSet :

```shell
python -m flask --app point_set_manager.api:create_app run \
  --host 127.0.0.1 --port 5000
```

**Terminal 2 — Triangulator**, configuré pour joindre le gestionnaire :

```shell
POINT_SET_MANAGER_URL=http://127.0.0.1:5000 \
  python -m flask --app triangulator.api:create_app run \
  --host 127.0.0.1 --port 5001
```

Laissez les deux commandes tourner. Ouvrez ensuite un troisième terminal,
placez-vous à la racine du dépôt et activez également l'environnement virtuel.

## 4. Créer un PointSet de démonstration

L'exemple utilise trois points non alignés, qui forment un seul triangle :
`(0, 0)`, `(1, 0)` et `(0, 1)`.

Le format binaire `PointSet` commence par un entier non signé de 4 octets
(nombre de points), suivi des coordonnées X et Y de chaque point sous forme de
floats 32 bits. Les valeurs sont encodées en little-endian :

```shell
python - <<'PY'
import struct

points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
point_set = struct.pack("<I", len(points))
point_set += b"".join(struct.pack("<ff", x, y) for x, y in points)

with open("/tmp/pointset-demo.bin", "wb") as output:
    output.write(point_set)

print(f"PointSet créé : {len(points)} points, {len(point_set)} octets")
PY
```

Envoyez ces octets au PointSetManager. Sa réponse contient le `pointSetId`
nécessaire pour demander la triangulation :

```shell
set -o pipefail
POINT_SET_ID=$(curl --fail --silent --show-error \
  -X POST http://127.0.0.1:5000/pointset \
  -H 'Content-Type: application/octet-stream' \
  --data-binary @/tmp/pointset-demo.bin \
  | python -c 'import json, sys; print(json.load(sys.stdin)["pointSetId"])')

printf 'PointSet enregistré avec l’identifiant : %s\n' "$POINT_SET_ID"
```

La réponse attendue est un UUID différent à chaque création, par exemple :

```text
PointSet enregistré avec l’identifiant : 4f3d96fe-d036-4ba3-b16b-a9e067875e29
```

## 5. Demander et décoder la triangulation

Appelez le Triangulator avec cet identifiant. La réponse est une structure
binaire `Triangles` :

```shell
curl --fail --silent --show-error \
  -H 'Accept: application/octet-stream' \
  --output /tmp/triangles-demo.bin \
  "http://127.0.0.1:5001/triangulation/$POINT_SET_ID"
```

Le format `Triangles` contient le `PointSet` (nombre et coordonnées des points),
puis un entier de 4 octets indiquant le nombre de triangles, suivi de trois
indices de sommet par triangle. Le script suivant décode et vérifie la réponse :

```shell
python - <<'PY'
import struct

with open("/tmp/triangles-demo.bin", "rb") as source:
    data = source.read()

point_count = struct.unpack_from("<I", data)[0]
points = [
    struct.unpack_from("<ff", data, 4 + index * 8)
    for index in range(point_count)
]
triangle_count_offset = 4 + point_count * 8
triangle_count = struct.unpack_from("<I", data, triangle_count_offset)[0]
triangles = [
    struct.unpack_from(
        "<III", data, triangle_count_offset + 4 + index * 12
    )
    for index in range(triangle_count)
]

assert point_count == 3
assert triangle_count == 1
assert set(triangles[0]) == {0, 1, 2}

print("Points :", points)
print("Triangles (indices des points) :", triangles)
PY
```

Résultat attendu :

```text
Points : [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
Triangles (indices des points) : [(2, 0, 1)]
```

L'ordre des trois indices peut varier ; ils doivent tous référencer les
indices `0`, `1` et `2`.

## 6. Arrêter les services et relancer la démonstration

Dans chacun des terminaux de serveur, utilisez `Ctrl+C`. Le PointSetManager
stocke les données en mémoire : après son redémarrage, il faut renvoyer le
PointSet à `POST /pointset` pour obtenir un nouvel identifiant.

## 7. Tests et outils de développement

Pour installer les outils nécessaires à ces vérifications, activez
l'environnement virtuel puis installez les dépendances de développement :

```shell
python -m pip install -r dev_requirements.txt
```

Les commandes du [`Makefile`](Makefile) permettent alors de lancer les vérifications :

```shell
make test
make unit_test
make perf_test
make coverage
make lint
make doc
```

`make test` inclut les tests de performance ; `make unit_test` les exclut.
`make doc` génère la documentation HTML dans `docs/`.
