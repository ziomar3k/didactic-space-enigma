let slideIndex = 0;

function showSlides() {
  let i;
  let slides = document.getElementsByClassName("mySlides");

  // Hide all slides
  for (i = 0; i < slides.length; i++) {
    slides[i].style.display = "none";
  }

  // Increment index and show the corresponding slide
  slideIndex++;
  if (slideIndex > slides.length) {
    slideIndex = 1;
  }
  slides[slideIndex - 1].style.display = "block";
}

function plusSlides(n) {
  // Increment or decrement the slide index based on the button pressed
  slideIndex += n;

  // Reset index to the last slide if it goes below 1
  if (slideIndex < 1) {
    slideIndex = document.getElementsByClassName("mySlides").length;
  }

  // Reset index to 1 if it exceeds the number of slides
  if (slideIndex > document.getElementsByClassName("mySlides").length) {
    slideIndex = 1;
  }

  // Show the corresponding slide
  showSlides();
}

// Call showSlides to initially display the first slide
showSlides();