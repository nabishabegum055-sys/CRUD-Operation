from flask import Flask, render_template, request, redirect, session
import json
import requests

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="templates/static"
)

app.secret_key = "secret123"

# =========================================================
# LOAD / SAVE USERS
# =========================================================

def load_users():
    try:
        with open("users.json", "r") as f:
            return json.load(f)
    except:
        return []


def save_users(users):
    with open("users.json", "w") as f:
        json.dump(users, f)


# =========================================================
# MONGODB BACKEND API
# =========================================================

BACKEND_URL = "http://localhost:3000/api/blog"


# =========================================================
# HOME + SEARCH
# =========================================================

@app.route("/")
def home():

    try:
        response = requests.get(BACKEND_URL)

        result = response.json()

        if result.get("success"):
            posts = result.get("data", [])
        else:
            posts = []

    except Exception as e:
        print("MongoDB API Error:", e)
        posts = []

    # Search
    q = request.args.get("q")

    if q:
        posts = [
            p for p in posts
            if q.lower() in p.get("title", "").lower()
        ]

    return render_template("index.html", posts=posts)


# =========================================================
# REGISTER
# =========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        users = load_users()

        users.append({
            "username": request.form["username"],
            "password": request.form["password"]
        })

        save_users(users)

        return redirect("/login")

    return render_template("register.html")


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        users = load_users()

        for u in users:

            if (
                u["username"] == request.form["username"]
                and
                u["password"] == request.form["password"]
            ):

                session["user"] = u["username"]

                return redirect("/")

    return render_template("login.html")


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")


# =========================================================
# CREATE BLOG
# =========================================================

@app.route("/create", methods=["GET", "POST"])
def create():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        title = request.form["title"]
        content = request.form["content"]

        blog_data = {
            "title": title,
            "content": content,
            "author": session["user"]
        }

        try:

            response = requests.post(
                BACKEND_URL + "/create",
                json=blog_data
            )

            result = response.json()

            print("Create Blog Response:", result)

            if result.get("success"):
                return redirect("/")

            return "Blog creation failed"

        except Exception as e:

            print("Create API Error:", e)

            return "Unable to connect to backend"

    return render_template("create.html")


# =========================================================
# VIEW INDIVIDUAL BLOG
# =========================================================

@app.route("/post/<id>")
def post(id):

    try:

        response = requests.get(
            f"{BACKEND_URL}/{id}"
        )

        result = response.json()

        if not result.get("success"):
            return "Blog Not Found"

        post_data = result.get("data")

        if not post_data:
            return "Blog Not Found"

        return render_template(
            "post.html",
            post=post_data
        )

    except Exception as e:

        print("Individual Blog API Error:", e)

        return "Unable to load blog"


# =========================================================
# EDIT BLOG
# =========================================================

@app.route("/edit/<id>", methods=["GET", "POST"])
def edit(id):

    try:

        # GET existing blog
        response = requests.get(
            f"{BACKEND_URL}/{id}"
        )

        result = response.json()

        if not result.get("success"):
            return "Blog Not Found"

        blog = result.get("data")

        # UPDATE BLOG
        if request.method == "POST":

            updated_data = {
                "title": request.form["title"],
                "content": request.form["content"],
                "author": blog.get("author", "")
            }

            update_response = requests.put(
                f"{BACKEND_URL}/{id}",
                json=updated_data
            )

            update_result = update_response.json()

            print("Update Response:", update_result)

            if update_result.get("success"):
                return redirect("/")

            return "Blog update failed"

        return render_template(
            "edit.html",
            post=blog
        )

    except Exception as e:

        print("Edit API Error:", e)

        return "Unable to update blog"


# =========================================================
# DELETE BLOG
# =========================================================

@app.route("/delete/<id>")
def delete(id):

    try:

        response = requests.delete(
            f"{BACKEND_URL}/{id}"
        )

        result = response.json()

        print("Delete Response:", result)

        if result.get("success"):
            return redirect("/")

        return "Blog delete failed"

    except Exception as e:

        print("Delete API Error:", e)

        return "Unable to delete blog"


# =========================================================
# RUN FLASK
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)