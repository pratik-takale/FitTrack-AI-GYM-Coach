
import time

from getpass import getpass

from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings

from app.schemas.replay import MissingPoseFrame

from scripts.generate_sample_pose import build_sample

def main():

    email = input("Enter user email: ")

    password = getpass("Enter password: ")

    sequence = build_sample()

    prefix = settings.API_V1_PREFIX

    with TestClient(app) as client:

        login = client.post(
            f"{prefix}/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        if login.status_code != 200:

            print("Login failed:", login.status_code)

            return

        token = login.json()["access_token"]

        with client.websocket_connect(
            f"{prefix}/ws/workout",

            headers={
                "origin": "http://localhost:5173"
            },
        ) as websocket:

            websocket.send_json({
                "type": "auth",
                "access_token": token,
            })

            authenticated = websocket.receive_json()

            assert authenticated["type"] == "authenticated"

            print("Authenticated successfully")

            websocket.send_json({
                "type": "start",
                "exercise_slug": sequence.exercise_slug,
                "smoothing_mode": "landmark",
            })

            started = websocket.receive_json()

            assert started["type"] == "workout_started"

            print("Workout started")

            for frame in sequence.frames:

                if isinstance(frame, MissingPoseFrame):

                    websocket.send_json({
                        "type": "no_pose",
                        "timestamp_ms": frame.timestamp_ms,
                    })

                else:

                    websocket.send_json({
                        "type": "pose",
                        "frame": frame.model_dump(
                            mode="json"
                        ),
                    })

                response = websocket.receive_json()

                assert response["type"] == "detection"

                result = response["result"]

                if result["rep_completed"]:

                    print(
                        f"Repetition completed: {result['reps']}"
                    )

                time.sleep(0.05)

            websocket.send_json({
                "type": "stop",
            })

            stopped = websocket.receive_json()

            assert stopped["type"] == "workout_stopped"

            print("Expected reps:", sequence.expected_reps)

            print("Detected reps:", stopped["reps"])

            assert stopped["reps"] == sequence.expected_reps

            print("WebSocket replay successful")

if __name__ == "__main__":

    main()