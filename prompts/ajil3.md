# Ажил 3 — self-healing: AI-аар шинэ локатор санал болгуулах

- AI: ChatGPT (chatgpt.com), загвар: GPT-6
- Огноо/цаг: 2026-12-18, 10:16 (шинэ чат)
- Оролт: унасан алдааны мессеж + demo-v2.html-ийн бүтэн DOM (Cmd+V-ээр буулгасан)

## Prompt

Playwright (TypeScript) тест `await page.locator('#loginBtn').click();` нь шинэчилсэн demo-v2.html дээр "TimeoutError: locator.click: Timeout 10000ms exceeded. waiting for locator('#loginBtn')" гэж унаж байна. Доор demo-v2.html-ийн DOM байна. Эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго, итгэлцлийн үндэслэлээ (хэр найдвартай вэ, ямар өөрчлөлтөд дахин эвдрэх вэ) тайлбарла.

## AI-ийн түүхий хариулт (хүснэгтийн tab-ыг `|` болгосон, бусад нь өөрчлөгдөөгүй)

#loginBtn локатор ажиллахгүй байгаа шалтгаан нь шинэчилсэн demo-v2.html DOM дотор id="loginBtn" гэсэн элемент байхгүйтэй холбоотой.

Шинэ DOM-д байгаа HTML:
<button class="btn btn-primary" type="submit">Нэвтрэх</button>

1. Санал болгох локатор
Хамгийн зөв сонголт:
await page.getByRole('button', { name: 'Нэвтрэх' }).click();

Энэ нь Playwright-ийн Role-based locator ашиглаж байгаа хувилбар юм.

2. Локаторуудын харьцуулалт
Локатор | Код | Найдвартай байдал
ID | #loginBtn | Ажиллахгүй
CSS class | .btn-primary | Дунд
Text | getByText('Нэвтрэх') | Сайн
Role + Name | getByRole('button', { name: 'Нэвтрэх' }) | Өндөр
CSS attribute | "button[type=""submit""]" | Сайн

3. Итгэлцлийн үндэслэл
1. Role + Name — хамгийн сайн сонголт
await page.getByRole('button', { name: 'Нэвтрэх' }).click();

Давуу тал:
- HTML-ийн semantic role буюу button-ийг ашиглана.
- Хэрэглэгчид харагдаж буй нэрээр элементийг олно.
- CSS class өөрчлөгдсөн ч ажиллана.
- Дизайны өөрчлөлтөд харьцангуй тэсвэртэй.
Дахин эвдрэх нөхцөл:
- Товчны текст Нэвтрэх-ээс өөрчлөгдөх.
- Button-ийг өөр элементээр солих.
- Accessibility name өөрчлөгдөх.

2. CSS class
await page.locator('.btn-primary').click();

Давуу тал:
- Одоогийн DOM дээр ажиллана.
- Богино, хэрэглэхэд хялбар.
Дахин эвдрэх нөхцөл:
- CSS class нэр өөрчлөгдөх.
- Ижил class-тай олон button үүсэх.

3. CSS attribute
await page.locator('button[type="submit"]').click();

Давуу тал:
- Submit товчийг шууд сонгоно.
- Товчны харагдах текст өөрчлөгдсөн ч ажиллана.
Дахин эвдрэх нөхцөл:
- type="submit" өөрчлөгдөх.
- Form дотор олон submit товч нэмэгдэх.

4. Эцсийн зөвлөмж
Recommended
import { test, expect } from '@playwright/test';

test('Хэрэглэгчид нэвтрэх товчийг дарна', async ({ page }) => {
    await page.goto('http://localhost:3000/demo-v2.html');

    const loginButton = page.getByRole('button', {
        name: 'Нэвтрэх'
    });

    await expect(loginButton).toBeVisible();
    await expect(loginButton).toBeEnabled();

    await loginButton.click();
});

Дүгнэлт:

getByRole('button', { name: 'Нэвтрэх' }) локаторыг сонгох нь хамгийн зөв. Учир нь CSS-ийн дизайн болон class нэр өөрчлөгдсөн ч товчны semantic бүтэц, нэр хэвээр байвал тест ажиллана.

Нэмэлтээр, урт хугацаанд UI тестийн тогтвортой байдлыг хангахын тулд data-testid="loginBtn" гэх мэт тусгай тестийн атрибут ашиглаж болно. Энэ тохиолдолд HTML-д уг атрибутыг нэмсний дараа:
await page.getByTestId('loginBtn').click();

гэж ашиглана. Энэ нь текст өөрчлөгдөхөд ч эвдрэхгүй боловч атрибутыг DOM-д хадгалах шаардлагатай.

## Оюутны шалгалт (AI-ийн хариултын дараа)

- AI-ийн санал болгосон `getByRole('button', { name: 'Нэвтрэх' })` локаторыг тестэд оруулж demo-v2.html дээр ажиллуулахад 1 passed (results/pw-v2-healed.txt).
- AI-ийн жишээ кодод `page.goto('http://localhost:3000/demo-v2.html')` гэж бичсэн. Манай demo нь локал сервергүй, file:// URL-аар нээгддэг тул энэ хаягийг ашиглаагүй, тестийн `pageUrl()` функцийг хэвээр хадгалсан.
- AI-ийн нэмэлт санал болох `getByTestId('loginBtn')` нь HTML-д `data-testid` атрибут байхыг шаардана. demo-v2.html-д ийм атрибут байхгүй тул туршаагүй.
