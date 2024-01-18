function passwordexposed() {
    var expose = document.getElementById("adminpasswordinput-(showpassword)");
    if (expose.type === "password") {
        expose.type = "text";
    } else {
        expose.type = "password";
    }
    }
