from src.links import drop_circles, link_names


def plan(*tasks):
    return {"deadline_days": None, "tasks": [{"name": n, "min": 1, "likely": 1, "max": 1, "depends_on": [
        {"task": a, "type": "FS"} for a in after]} for n, *after in tasks]}


def links(p):
    return [[d["task"] for d in t["depends_on"]] for t in p["tasks"]]


def test_a_varied_name_points_to_its_task():
    assert links(link_names(plan(["Reserva de la sala"], ["Entradas", "Sala reservada"]))) == [[], ["Reserva de la sala"]]


def test_exact_names_and_unknown_names_stay():
    given = plan(["Pintar"], ["Pintar el techo"], ["Mudanza", "Pintar", "Flete"])
    assert links(link_names(given)) == [[], [], ["Pintar", "Flete"]]


def test_a_tie_is_not_guessed():
    assert links(link_names(plan(["Compra de mesas"], ["Compra de sillas"], ["Abrir", "Compras"]))) == [[], [], ["Compras"]]


def test_a_task_never_points_to_itself_and_the_input_is_kept():
    given = plan(["Sala reservada", "Reservar sala"])
    assert links(link_names(given)) == [["Reservar sala"]]
    given = plan(["Reserva de la sala"], ["Entradas", "Sala reservada"])
    link_names(given)
    assert links(given) == [[], ["Sala reservada"]]


def test_circles_lose_the_link_to_the_later_task():
    assert links(drop_circles(plan(["Pintar", "Mudar"], ["Mudar", "Pintar"]))) == [[], ["Pintar"]]
    assert links(drop_circles(plan(["Pintar", "Pintar"], ["Mudar", "Pintar"]))) == [[], ["Pintar"]]
    assert links(drop_circles(plan(["A", "C"], ["B", "A"], ["C", "B"]))) == [[], ["A"], ["B"]]


def test_links_outside_a_circle_stay_even_if_they_point_forward():
    given = plan(["Mudar", "Pintar"], ["Pintar"], ["Limpiar", "Mudar", "Flete"])
    assert drop_circles(given) == given


def test_only_the_links_of_the_circle_are_dropped():
    given = plan(["Mudar", "Pintar", "Embalar"], ["Pintar", "Mudar"], ["Embalar"])
    assert links(drop_circles(given)) == [["Embalar"], ["Mudar"], []]
