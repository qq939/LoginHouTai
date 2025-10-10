// 表单验证和交互逻辑
document.addEventListener('DOMContentLoaded', function() {
    // 获取表单元素
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');

    // 添加表单验证函数
    function validateForm(form) {
        let isValid = true;
        
        // 清除所有错误信息
        const errorMessages = form.querySelectorAll('.error-message');
        errorMessages.forEach(message => {
            message.style.display = 'none';
        });
        
        const inputs = form.querySelectorAll('input[required]');
        inputs.forEach(input => {
            input.classList.remove('error');
            
            // 检查是否为空
            if (!input.value.trim()) {
                showError(input, '此字段不能为空');
                isValid = false;
                return;
            }
            
            // 根据输入类型进行特定验证
            if (input.type === 'email') {
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                if (!emailRegex.test(input.value)) {
                    showError(input, '请输入有效的电子邮箱地址');
                    isValid = false;
                }
            }
            
            // 密码长度验证
            if (input.type === 'password' && input.id === 'password') {
                if (input.value.length < 6) {
                    showError(input, '密码长度至少为6个字符');
                    isValid = false;
                }
            }
            
            // 确认密码验证
            if (input.id === 'confirmPassword') {
                const password = form.querySelector('#password').value;
                if (input.value !== password) {
                    showError(input, '两次输入的密码不一致');
                    isValid = false;
                }
            }
        });
        
        return isValid;
    }
    
    // 显示错误信息
    function showError(input, message) {
        input.classList.add('error');
        
        // 检查是否已存在错误消息元素
        let errorElement = input.nextElementSibling;
        if (!errorElement || !errorElement.classList.contains('error-message')) {
            errorElement = document.createElement('div');
            errorElement.className = 'error-message';
            input.parentNode.insertBefore(errorElement, input.nextSibling);
        }
        
        errorElement.textContent = message;
        errorElement.style.display = 'block';
    }
    
    // 登录表单提交处理
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            if (validateForm(loginForm)) {
                // 收集表单数据
                const formData = {
                    username: loginForm.querySelector('#username').value,
                    password: loginForm.querySelector('#password').value,
                    remember: loginForm.querySelector('#remember')?.checked || false
                };
                
                // 发送登录请求
                fetch('/api/login', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(formData)
                })
                .then(response => {
                    if (!response.ok) {
                        throw new Error('登录失败');
                    }
                    return response.json();
                })
                .then(data => {
                    // 登录成功，重定向到首页或仪表板
                    alert('登录成功！');
                    window.location.href = 'index.html';
                })
                .catch(error => {
                    // 显示登录错误
                    alert('登录失败: ' + error.message);
                });
            }
        });
    }
    
    // 注册表单提交处理
    if (registerForm) {
        registerForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            if (validateForm(registerForm)) {
                // 收集表单数据
                const formData = {
                    username: registerForm.querySelector('#username').value,
                    email: registerForm.querySelector('#email').value,
                    password: registerForm.querySelector('#password').value
                };
                
                // 发送注册请求
                fetch('/api/register', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(formData)
                })
                .then(response => {
                    if (!response.ok) {
                        throw new Error('注册失败');
                    }
                    return response.json();
                })
                .then(data => {
                    // 注册成功，重定向到登录页面
                    alert('注册成功！请登录您的账号。');
                    window.location.href = 'login.html';
                })
                .catch(error => {
                    // 显示注册错误
                    alert('注册失败: ' + error.message);
                });
            }
        });
    }
});