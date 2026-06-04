document.querySelectorAll('.dropdown').forEach(drop => {
    const btn = drop.querySelector('.dropbtn');
    const menu = drop.querySelector('.dropdown-content');

    btn.addEventListener('click', function (e) {
        e.stopPropagation();
        menu.classList.toggle('show');
        drop.classList.toggle('open');
    });

    menu.querySelectorAll('a').forEach(option => {
        option.addEventListener('click', function (e) {
            const value = this.dataset.value;

            drop.className = drop.className
                .split(' ')
                .filter(c => !c.startsWith('selected-'))
                .join(' ');

            if (value !== 'all') {
                drop.classList.add('selected-' + value);
            }
        });
    });
});

document.addEventListener('click', function () {
    document.querySelectorAll('.dropdown').forEach(drop => {
        drop.querySelector('.dropdown-content').classList.remove('show');
        drop.classList.remove('open');
    });
});