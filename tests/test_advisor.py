from app.core.advisor import HomeProfile, recommend


def test_recommend_dense_apartment():
    advice = recommend(
        HomeProfile(
            rooms=3,
            floors=1,
            thick_walls=False,
            device_count=20,
            main_use="streaming",
            has_wifi6e_devices=True,
            apartment_dense=True,
        )
    )
    assert 35 <= advice.score <= 95
    assert "GHz" in advice.primary_band
    assert advice.router_placement


def test_recommend_large_home_mentions_mesh():
    advice = recommend(
        HomeProfile(rooms=8, floors=2, thick_walls=True, device_count=25)
    )
    blob = " ".join(advice.upgrade_path + [advice.secondary_band]).lower()
    assert "mesh" in blob
