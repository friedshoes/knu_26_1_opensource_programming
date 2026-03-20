import pytest

from app import app, db, Board


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "test.db"
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{db_path}",
    )

    with app.app_context():
        db.drop_all()
        db.create_all()

        db.session.add_all(
            [
                Board(name="alice", content="파스타 먹고 싶다"),
                Board(name="bob", content="오늘은 치킨"),
                Board(name="charlie", content="치킨+콜라 최고"),
            ]
        )
        db.session.commit()

    with app.test_client() as test_client:
        yield test_client


# RED: 아직 구현되지 않은 메시지 검색 기능의 기대 동작
# 요구사항: keyword를 포함한 게시글만 반환하고, 200 OK를 리턴해야 한다.
def test_search_messages_returns_only_matching_posts(client):
    response = client.get("/messages/search?keyword=치킨")

    assert response.status_code == 200

    body = response.get_data(as_text=True)
    assert "치킨" in body
    assert "파스타" not in body
