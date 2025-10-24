import json
import random
import test_solution
import datetime


def solve(dataset_txt):
    dataset = json.loads(dataset_txt)

    target_grid = dataset["grid"]
    H = len(target_grid)
    W = len(target_grid[0])
    max_actions = dataset["maxActions"]
    max_jokers = dataset["maxJokers"]
    max_joker_size = dataset["maxJokerSize"]

    current_grid = [[0 for _ in range(W)] for _ in range(H)]
    actions = []
    jokers_used = 0

    def compute_score(g1, g2):
        """Compte le nombre de pixels corrects"""
        return sum(1 for y in range(H) for x in range(W) if g1[y][x] == g2[y][x])

    def apply_action(grid, action):
        """Applique une action sur une grille (copie locale)"""
        new_grid = [row[:] for row in grid]
        parts = action.split()
        if parts[0] == "RECT":
            _, x1, y1, x2, y2, c = parts
            x1, y1, x2, y2, c = map(int, (x1, y1, x2, y2, c))
            for y in range(y1, y2 + 1):
                for x in range(x1, x2 + 1):
                    new_grid[y][x] = c
        elif parts[0] == "JOKER":
            _, x1, y1, x2, y2 = parts
            x1, y1, x2, y2 = map(int, (x1, y1, x2, y2))
            for y in range(y1, y2 + 1):
                for x in range(x1, x2 + 1):
                    new_grid[y][x] = target_grid[y][x]
        return new_grid

    def get_error_pixels(grid):
        """Retourne la liste des pixels mal colorés"""
        return [(x, y) for y in range(H) for x in range(W)
                if grid[y][x] != target_grid[y][x]]
    
    print(f"🔁 Démarrage de la résolution sur une grille {W}x{H}...")
    while len(actions) < max_actions:
        error_pixels = get_error_pixels(current_grid)
        if not error_pixels:
            print("✅ Fresque parfaitement reproduite !")
            break

        best_action = None
        best_gain = 0
        best_new_grid = None

        # Test de plusieurs actions candidates (Monte Carlo)
        for _ in range(200):  # on augmente pour meilleure exploration
            (x1, y1) = random.choice(error_pixels)
            color = target_grid[y1][x1]

            # Choix aléatoire entre RECT et JOKER
            if jokers_used < max_jokers and random.random() < 0.15:
                w = random.randint(1, min(4, W - x1))
                h = random.randint(1, min(4, H - y1))
                if w * h <= max_joker_size:
                    x2, y2 = x1 + w - 1, y1 + h - 1
                    action = f"JOKER {x1} {y1} {x2} {y2}"
                else:
                    continue
            else:
                w = random.randint(1, min(5, W - x1))
                h = random.randint(1, min(5, H - y1))
                x2, y2 = x1 + w - 1, y1 + h - 1
                action = f"RECT {x1} {y1} {x2} {y2} {color}"

            new_grid = apply_action(current_grid, action)
            gain = compute_score(new_grid, target_grid) - compute_score(current_grid, target_grid)

            if gain > best_gain:
                best_gain = gain
                best_action = action
                best_new_grid = new_grid

        if best_action:
            actions.append(best_action)
            current_grid = best_new_grid
            if best_action.startswith("JOKER"):
                jokers_used += 1
        else:
            print("⚠️  Plus d’amélioration possible, arrêt.")
            break

        if len(actions) % 10 == 0:
            progress = compute_score(current_grid, target_grid) / (H * W) * 100
            print(f"➡️  Progression: {progress:.2f}% avec {len(actions)} actions")

    print("🏁 Résolution terminée.")
    return "\n".join(actions)


if __name__ == '__main__':
    dataset_file = "5_banksy"  # Ton dataset doit être dans datasets/mchat.json
    dataset = open(f'datasets/{dataset_file}.json').read()

    print('---------------------------------')
    print(f'Solving {dataset_file}')
    solution = solve(dataset)
    print('---------------------------------')

    score, is_valid, message = test_solution.get_solution_score(solution, dataset)

    print(message)
    print(f'Score: {score:_}')

    if is_valid:
        date = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        file_name = f'solutions/{dataset_file}_{score}_{date}.txt'
        with open(file_name, 'w') as f:
            f.write(solution)
        print(f'✅ Solution enregistrée dans {file_name}')
    else:
        print('❌ Solution invalide — à vérifier.')
