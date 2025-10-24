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

    # Grille initiale (toute blanche = 0)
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
        else:  # JOKER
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

    # Boucle principale (Monte Carlo amélioré)
    while len(actions) < max_actions:
        error_pixels = get_error_pixels(current_grid)
        if not error_pixels:
            break  # Fresque parfaite !

        best_action = None
        best_gain = 0
        best_new_grid = None

        # Génération de plusieurs actions candidates
        for _ in range(200):  # plus on teste, plus on est précis
            (x1, y1) = random.choice(error_pixels)
            color = target_grid[y1][x1]

            # Décider RECT ou JOKER
            if jokers_used < max_jokers and random.random() < 0.15:
                # Crée un petit joker autour d’un pixel
                w = random.randint(1, min(4, W - x1))
                h = random.randint(1, min(4, H - y1))
                if w * h <= max_joker_size:
                    x2, y2 = x1 + w - 1, y1 + h - 1
                    action = f"JOKER {x1} {y1} {x2} {y2}"
                else:
                    continue
            else:
                # Crée un rectangle de couleur uniforme
                w = random.randint(1, min(5, W - x1))
                h = random.randint(1, min(5, H - y1))
                x2, y2 = x1 + w - 1, y1 + h - 1
                action = f"RECT {x1} {y1} {x2} {y2} {color}"

            # Simuler et évaluer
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
            # Si aucune action utile, on arrête
            break
    return "\n".join(actions)


if __name__ == '__main__':
    dataset_file = "1_example"
    dataset = open(f'datasets/{dataset_file}.json').read()

    print('---------------------------------')
    print(f'Solving {dataset_file}')
    solution = solve(dataset)
    print('---------------------------------')
    score, is_valid, message = test_solution.get_solution_score(solution, dataset)

    if is_valid:
        print('✅ Solution is valid!')
        print(f'Message: {message}')
        print(f'Score: {score:_}')
        
        save = input('Save solution? (y/n): ')
        if save.lower() == 'y':
            date = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            file_name = f'solutions/{dataset_file}_{score}_{date}.txt'

            with open(file_name, 'w') as f:
                f.write(solution)
            print('Solution saved')
        else:
            print('Solution not saved')
        
    else:
        print('❌ Solution is invalid')
        print(f'Message: {message}')


