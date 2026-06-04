const arrow = document.querySelector('.arrow');
const buttons = document.querySelectorAll('.menu button');
const menu = document.querySelector('.menu');

function moveArrow(button) {
    const rect = button.getBoundingClientRect();
    const menuRect = menu.getBoundingClientRect();
    arrow.style.top = (rect.top - menuRect.top + rect.height / 2) + 'px';
}

moveArrow(buttons[0]);

buttons.forEach(button => {
    button.addEventListener('mouseenter', () => {
        moveArrow(button);
    });
});