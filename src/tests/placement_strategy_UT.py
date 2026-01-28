from src.placement_strategy import TapEaseV1Strategy

strategy = TapEaseV1Strategy()
print(strategy.priority_coords(5, 4))
print(strategy.rank_matrix(5, 4))