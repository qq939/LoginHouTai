document.addEventListener('DOMContentLoaded', function() {
    // 创建五彩纸屑效果
    const confettiContainer = document.querySelector('.confetti-container');
    const colors = ['#ff6b6b', '#4ecdc4', '#ffcc00', '#a17fe0', '#ff9a9e'];
    
    for (let i = 0; i < 100; i++) {
        const confetti = document.createElement('div');
        confetti.style.width = Math.random() * 10 + 5 + 'px';
        confetti.style.height = Math.random() * 10 + 5 + 'px';
        confetti.style.background = colors[Math.floor(Math.random() * colors.length)];
        confetti.style.position = 'absolute';
        confetti.style.top = '-50px';
        confetti.style.left = Math.random() * 100 + '%';
        confetti.style.opacity = Math.random() + 0.5;
        confetti.style.transform = 'rotate(' + Math.random() * 360 + 'deg)';
        confetti.style.borderRadius = Math.random() > 0.5 ? '50%' : '0';
        
        // 添加动画
        confetti.style.animation = `fall ${Math.random() * 3 + 2}s linear infinite`;
        confetti.style.animationDelay = Math.random() * 5 + 's';
        
        // 添加关键帧动画
        const keyframes = `
            @keyframes fall {
                0% {
                    top: -50px;
                    transform: translateX(0) rotate(0deg);
                }
                100% {
                    top: 100vh;
                    transform: translateX(${Math.random() * 100 - 50}px) rotate(${Math.random() * 360}deg);
                }
            }
        `;
        
        const style = document.createElement('style');
        style.innerHTML = keyframes;
        document.head.appendChild(style);
        
        confettiContainer.appendChild(confetti);
    }
    
    // 添加音乐播放
    const audioElement = document.createElement('audio');
    audioElement.autoplay = true;
    audioElement.loop = true;
    audioElement.volume = 0.5;
    audioElement.innerHTML = '<source src="https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3" type="audio/mp3">';
    document.body.appendChild(audioElement);
    
    // 添加生日祝福文字动画
    const title = document.querySelector('.title');
    const subtitle = document.querySelector('.subtitle');
    const age = document.querySelector('.age');
    
    title.style.opacity = '0';
    subtitle.style.opacity = '0';
    age.style.opacity = '0';
    
    setTimeout(() => {
        title.style.transition = 'opacity 1s ease-in-out';
        title.style.opacity = '1';
    }, 500);
    
    setTimeout(() => {
        age.style.transition = 'opacity 1s ease-in-out, transform 1s ease-in-out';
        age.style.opacity = '1';
        age.style.transform = 'scale(1.2)';
    }, 1500);
    
    setTimeout(() => {
        subtitle.style.transition = 'opacity 1s ease-in-out';
        subtitle.style.opacity = '1';
    }, 2500);
});