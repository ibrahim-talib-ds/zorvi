import json
from pathlib import Path
root=Path("/home/ibrahim/Projects/zorvi/course-content/07-html-and-css")
notes={
"Links and Navigation":(
"A link lets a visitor move from one page to another. HTML uses the a element for links. The most important part is href: it tells the browser the destination. The words between the opening and closing a tags are what the visitor clicks.",
"Start with an opening a tag. Put href inside it. Write a clear name between the tags, then close the element. Use a full address for another website. Use a file name for another page in your own project. A nav element can group links that help people move around the site.",
"Make three pages named index.html, about.html, and contact.html. Add links between them. Add a nav section to index.html with links named Home, About, and Contact.",
"Use href=\"about.html\" for the About page and href=\"contact.html\" for the Contact page. The link text should describe the destination. Keep all three files in the same folder for this exercise.",
"Check the destination path. The href belongs inside the opening a tag. Use meaningful link text rather than writing only click here."),
"Images and Accessible Alternative Text":(
"An image makes a page more useful when it shows something the words cannot explain as clearly. The img element displays an image. The src attribute gives the file location. The alt attribute describes the image for someone who cannot see it or when the image cannot load.",
"Put the image file in your project folder. A common way is to create a folder called images. If the file is named campus.jpg, its path is images/campus.jpg. Write img with src and alt. The img element does not need a closing tag. Write alt text that explains the important information in the picture, not just the file name.",
"Add a photograph to an About page. Save it in an images folder. Write useful alt text that tells the visitor what the photograph shows. Then temporarily change the src file name and notice what happens when the image cannot load.",
"Use <img src=\"images/campus.jpg\" alt=\"The main entrance of the university campus\">. Restore the correct file name after testing. If an image is only decorative, use an empty alt value: alt=\"\".",
"Check the spelling and file extension. The image path starts from the HTML file. Do not leave out alt. Do not write a long paragraph in alt; describe the useful information briefly."),
"Ordered Lists, Unordered Lists, and Description Lists":(
"Lists help visitors scan information. Use an unordered list when the order does not matter, such as a shopping list. Use an ordered list when the order matters, such as instructions. Use a description list for terms and their explanations.",
"Every list item in ul or ol belongs inside li. For a description list, use dl around the group, dt for the term, and dd for its explanation. Do not put plain text directly inside ul or ol. Keep each item short enough to scan easily.",
"Make an unordered list of five subjects. Make an ordered list of the steps for opening your HTML page. Add a description list with three web terms and their meanings.",
"Use ul with five li elements for subjects. Use ol with three or more li elements for the steps. Use dl with dt and dd pairs for the terms and definitions.",
"Choose ol only when order matters. Do not forget li around each item. Do not use a list only to create indentation; choose it when the content is genuinely a list."),
"File Paths, Folders, and Page Links":(
"A path tells the browser where a file is saved. A relative path starts from the folder containing the current HTML file. A root-relative path starts from the website root. A full URL points to a location on the internet.",
"Keep your project organised. Put HTML pages in the project folder and images in an images folder. From index.html, the path images/logo.png means open the images folder and find logo.png. If a page is inside pages, use pages/about.html. To move up one folder, use ../, but avoid confusing folder structures.",
"Create a project with index.html, an images folder containing logo.png, and a pages folder containing about.html. Add the logo to index.html and link to pages/about.html.",
"Use src=\"images/logo.png\" for the image and href=\"pages/about.html\" for the page link. The folder and file names must match exactly.",
"When a link or image fails, check the path one folder at a time. Check spelling, letter case, and file extension. Do not assume the file is in the same folder."),
"Semantic Elements: header, nav, main, and footer":(
"Semantic HTML uses elements that describe the job of each part of a page. header introduces a page or section. nav groups important navigation links. main contains the main content. footer contains closing information such as contact details or copyright.",
"Start by dividing your page into its large parts. Put the site name or page introduction in header. Put the main navigation links in nav. Put the unique content of the page in main. Put closing information in footer. These elements do not automatically create a design; CSS will control their appearance later.",
"Take your portfolio page and organise it into header, nav, main, and footer. Keep your existing heading and paragraphs, but move each one into the correct region.",
"Put the site heading in header, the navigation links in nav, the page's main information in main, and copyright or contact information in footer. Use one main element for the page's main content.",
"Do not use main for every section. Do not choose a semantic element only because it looks different. Its purpose is to describe the content."),
"Sections, Articles, and Content Grouping":(
"Use section to group content about one topic. Use article for a piece of content that can make sense on its own, such as a news story, blog post, or forum post. Both help organise a long page.",
"Give a section a heading so visitors know what the group is about. An article can sit inside a section. For example, a Latest News section can contain several separate articles. If a piece of content could be shared by itself and still make sense, article may be a good choice.",
"Create a Latest News section with two articles. Give each article its own h3 heading and a short paragraph. Add a section heading above both stories.",
"The section heading can be h2. Each story can be an article with an h3 and p. Keep each article focused on one story.",
"Do not wrap every paragraph in article. Do not create a section without a clear topic. Use a normal div only when no semantic element fits."),
"Accessibility Basics and Meaningful HTML":(
"Accessibility means making a website usable by people with different abilities and ways of browsing. Good HTML is a strong starting point. Clear headings help people understand the page. Labels explain form fields. Alt text describes useful images. Links and buttons should work with a keyboard.",
"Use headings in a logical order. Give every form control a label connected by for and id. Write alt text for informative images. Use a real button for an action and a real link for navigation. Keep the keyboard focus visible so people can see which control is selected.",
"Review your portfolio. Check the heading order, add useful alt text to informative images, connect labels to form fields, and test the links by using the Tab and Enter keys.",
"A good review fixes heading order, adds accurate alt descriptions, connects every label to its input, and ensures each link can receive keyboard focus. A button should perform an action.",
"Do not use placeholder text instead of a label. Do not remove focus outlines without providing a clear replacement. Do not use a link when the user is performing an action."),
"Metadata, Titles, and Search-Friendly Pages":(
"Metadata is information about a page. It is placed inside head. The title appears in the browser tab and is often used as the clickable title in search results. A description can summarise the page for search engines and visitors.",
"Every page should have a useful title. Write a short description that honestly explains the page. Add the viewport meta element so mobile browsers use the device width. Use the character encoding declaration so text is read correctly. Metadata does not replace good page content.",
"Write a title and description for your student portfolio. Add the character encoding and viewport meta elements inside head. Open the page and check the browser tab.",
"Use <meta charset=\"UTF-8\">, a clear title element, a description meta element, and <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">.",
"Do not put metadata in body. Do not repeat the same title on every page if the pages have different purposes. Do not write a description that does not match the page."),
"Form Basics and Labels":(
"A form gives visitors a way to send information. A form can contain text fields, email fields, choices, and buttons. The label tells the visitor what to enter. The name attribute identifies the value when the form is submitted.",
"Start with a form element. Add a label for each field. The label's for value must match the input's id. Add a name to the input so its value can be sent. A submit button sends the form. The action tells the browser where to send it; a real website needs a server endpoint to receive the data.",
"Build a contact form with a name field, an email field, and a Send button. Connect each label to its field. Give each input a different id and a useful name.",
"Use form, label, input, and button. Match label for=\"name\" with input id=\"name\". Match label for=\"email\" with input id=\"email\". Give the button type=\"submit\".",
"Do not use placeholder as the only label. Do not repeat IDs. HTML can display and submit a form, but it does not save the information without a server."),
"Input Types and Built-in Validation":(
"Input types tell the browser what kind of information a field should receive. The email type checks for an email-like value. number is for numbers. date gives a date picker in many browsers. required tells the browser that a field must be filled in.",
"Choose the input type that matches the question. Add min and max to limit a number. Add required when the field must not be empty. Browser validation helps the visitor correct simple mistakes, but a server must also validate the submitted data because browser checks can be bypassed.",
"Add a required email field, a number field for age with a sensible minimum and maximum, and a date field. Test the form with an empty email and with a value that is not an email address.",
"Use type=\"email\" required for email. Use type=\"number\" min=\"1\" max=\"120\" for age. Use type=\"date\" for a date. Add a label to each field.",
"Do not use type=\"text\" for every input. Do not trust browser validation as your only protection. Always validate important data on the server too."),
"Select Menus, Textareas, and Buttons":(
"A select menu lets a visitor choose one option from a list. A textarea is for longer text, such as a message. A button performs an action, such as submitting a form.",
"Put option elements inside select. Each option should have a value and readable text. Give textarea a label and a name. Use a button with type submit to send a form. Use type button for a button that should not submit the form.",
"Add a select menu for choosing HTML, CSS, or both. Add a textarea for a message. Add a submit button. Connect a label to each control.",
"Use select with three option elements, textarea with a matching label, and button type=\"submit\". Make sure every field has a name if its value should be submitted.",
"Do not put options outside select. Do not use a button without thinking about its type inside a form. Do not forget labels."),
"HTML Tables for Real Data":(
"A table presents information arranged in rows and columns. Use a table for data such as a timetable or price list, not to position parts of a website. A heading cell tells visitors what a column or row means.",
"Use table to contain the data. Use caption to give the table a name. Use thead for the heading row and tbody for the data rows. Use tr for each row, th for a heading cell, and td for a normal data cell. Add scope=\"col\" to column headings to make their purpose clearer.",
"Create a weekly study timetable with a caption, three column headings, and at least three data rows. Use th for the headings and td for the timetable values.",
"Use table, caption, thead, tbody, tr, th, and td. Keep each row's number of cells consistent so the columns line up.",
"Do not use a table to create the page layout. Do not use td for every cell; use th for headings. Give the table a caption or another clear label."),
"What CSS Does and How to Add It":(
"HTML gives a page its content and structure. CSS controls its appearance. With CSS you can change colours, fonts, spacing, borders, and layout. A separate CSS file keeps the design rules away from the HTML content.",
"Create styles.css in the same folder as index.html. Inside head, add a link element with rel=\"stylesheet\" and href=\"styles.css\". Then write CSS rules in styles.css. The browser follows the link and applies those rules to the HTML elements.",
"Connect styles.css to index.html. Add a rule that changes the body text colour and font. Refresh the browser and confirm that the page changes.",
"Use <link rel=\"stylesheet\" href=\"styles.css\"> inside head. In styles.css, write a body rule with color and font-family.",
"If no style appears, check the href path and exact file name. The link element belongs in head. CSS rules do not need HTML tags around them."),
"CSS Selectors and Declarations":(
"A selector tells CSS which HTML elements to style. A declaration tells the browser what change to make. A declaration contains a property and a value.",
"Write the selector first. Add an opening curly brace. Inside, write property, colon, value, and semicolon. Finish with a closing curly brace. A type selector such as p selects all paragraphs. A class selector begins with a dot. An ID selector begins with a hash sign.",
"Write one rule for all h1 elements, one rule for a class named note, and one rule for an element with the ID page-title. Change their colour or alignment.",
"Use h1 { color: navy; }, .note { background-color: lightyellow; }, and #page-title { text-align: center; }.",
"Check every brace, colon, and semicolon. In HTML, write class=\"note\" without the dot. The dot belongs in the CSS selector."),
"Colors, Units, and Measurements":(
"CSS can use colour names, hexadecimal colours, and other colour formats. Measurements tell the browser how large or far apart something should be. Different units are useful for different jobs.",
"Use px for a fixed small measurement such as a border. Use rem for text and spacing that should scale with the root font size. Use percentages when an element should take a share of its parent's width. Use max-width to stop content from becoming too wide.",
"Set a readable text colour, a light background, and a container width that can shrink on a small screen. Try changing a font size from px to rem and compare it.",
"Example: body { color: #263238; background: #f5f7fa; }. A container can use width: 90%; max-width: 1100px; margin: 0 auto.",
"Do not make text too small. Check colour contrast. Avoid fixed widths for large page containers because they can cause horizontal scrolling."),
"Fonts, Text, and Readability":(
"Typography is the way text looks on a page. Good typography makes information easier to read. Font family, size, weight, line height, and text width all affect reading comfort.",
"Choose a clear font and include a fallback. Use a larger size for main headings than paragraphs. Line height controls the space between lines. A comfortable paragraph line height is often around 1.5 or 1.6. A maximum text width can stop long lines from becoming difficult to follow.",
"Style the body with a readable font and line height. Make the main heading larger. Limit paragraph width so each line is not too long. Check the result on a laptop and a phone.",
"Use font-family: Arial, sans-serif; line-height: 1.6; and a paragraph max-width such as 65ch. Set the h1 font-size larger than the body text.",
"Do not use many different fonts without a reason. Do not use very long lines or tiny text. Make sure the text colour is easy to read against its background."),
"The CSS Box Model":(
"Every element is displayed as a box. The box has content, padding, border, and margin. Understanding these four parts helps you control spacing and size.",
"Content is the text, image, or child content. Padding is the space between content and border. Border is the visible edge. Margin is the space outside the border. When a card looks too large, check all four parts instead of changing only its width.",
"Create a card with a width, padding, border, and margin. Change padding and margin separately. Notice which space changes inside the card and which space changes outside it.",
"Use .card { width: 300px; padding: 20px; border: 2px solid #ccc; margin: 16px; }. Padding is inside the border; margin is outside.",
"Do not mix up padding and margin. Remember that the default width calculation may add padding and border outside the content width; box-sizing can make this easier."),
"Box Sizing, Width, and Overflow":(
"Width and height control the size of an element. The box-sizing property changes how the browser calculates that size. Overflow controls what happens when content does not fit.",
"With content-box, the declared width applies to the content and padding and border are added. With border-box, the declared width includes content, padding, and border. Many projects set box-sizing: border-box on every element. Use max-width: 100% to stop an element from becoming wider than its parent.",
"Add a border-box rule for all elements. Create a container that is 90% wide and has a maximum width. Test the page at a narrow browser width.",
"Use * { box-sizing: border-box; }. Then use .container { width: 90%; max-width: 1000px; margin: 0 auto; }.",
"If the page scrolls sideways, inspect fixed widths, large padding, and wide images. Use overflow only when you understand what content may be hidden or scrolled."),
"Display, Position, and Visibility":(
"The display property changes how an element takes up space. Position changes where an element is placed. These properties affect how content flows on the page.",
"Block elements normally start on a new line. Inline elements stay inside a line of text. Inline-block elements can sit in a line while accepting width and height. Position can be static, relative, absolute, fixed, or sticky. Start with normal document flow and use positioning only when needed.",
"Place two small labels beside each other using inline-block. Then make a notice sticky near the top of a long page. Test how it behaves while scrolling.",
"Use display: inline-block for the labels. For the notice, use position: sticky; top: 1rem; and make sure it has a suitable containing area.",
"Do not use absolute positioning for the whole page. It can cause elements to overlap when text size or screen width changes. Flexbox and Grid are usually better for page layout."),
"Borders, Backgrounds, Shadows, and States":(
"CSS can give a component a background, border, rounded corners, and shadow. A state style shows how an element responds to actions such as hover or keyboard focus.",
"Start with a simple background and border. Use border-radius to round corners. Use box-shadow gently. For interactive elements, style hover and focus-visible states. Keyboard users need to see which link or button currently has focus.",
"Create a button with a background colour, readable text, rounded corners, and padding. Add a hover style and a visible focus outline. Test it with a mouse and with the Tab key.",
"Use .button:hover for the mouse state and .button:focus-visible for keyboard focus. Keep a clear outline so keyboard users can see the active control.",
"Do not remove the focus outline without adding a visible replacement. Do not use colour alone to communicate an important state."),
"Flexbox: Main Axis and Cross Axis":(
"Flexbox helps arrange items in one direction: a row or a column. It is useful for navigation bars, button groups, and rows of cards.",
"Put display: flex on the parent element. The direct children become flex items. The main axis follows flex-direction. By default it is a row. justify-content arranges items along the main axis. align-items arranges items across the main axis. gap adds space between items.",
"Create a navigation bar with a site name and three links. Align the site name on the left and the links on the right. Make the items line up vertically.",
"Use display: flex; justify-content: space-between; align-items: center; gap: 1rem; on the navigation parent.",
"If nothing changes, check that display:flex is on the parent. The child elements are the items being arranged."),
"Flexbox Wrapping, Sizing, and Alignment":(
"Flexbox can wrap items onto another line when there is not enough room. It can also let items grow or shrink to share the available space.",
"Use flex-wrap: wrap on the parent. The flex property on each child controls grow, shrink, and the starting size. A flexible starting size helps cards fit different screen widths. Use gap to keep equal space between cards.",
"Create three cards in a flex container. Let them wrap when the page becomes narrow. Give each card a starting size around 220px and allow it to grow.",
"Use .cards { display: flex; flex-wrap: wrap; gap: 1rem; } and .card { flex: 1 1 220px; }.",
"A fixed width can make cards overflow. Test with different screen sizes and let the items wrap."),
"CSS Grid: Rows, Columns, and Gaps":(
"CSS Grid is useful when you need rows and columns together. It is often used for image galleries, card collections, and page layouts.",
"Put display: grid on the parent. Use grid-template-columns to choose the columns. The repeat function can create equal columns. The fr unit shares available space. Use gap for space between rows and columns.",
"Create a gallery with six cards. Make three equal columns on a wide screen and add space between each card.",
"Use .gallery { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; }.",
"If the columns are too narrow, use fewer columns or a responsive rule. Grid affects the direct children of the grid container."),
"Grid Areas and Practical Page Layouts":(
"Grid areas let you give names to parts of a layout. This can make a page with a sidebar and main content easier to understand.",
"First, set display: grid on the parent. Then write a layout using names in grid-template-areas. Give each child the matching grid-area name. The names must match exactly. You can change the named layout inside a media query for smaller screens.",
"Build a page with a sidebar and main content. Give the sidebar and content their own grid areas. On a narrow screen, change the layout to one column.",
"Use grid-template-areas: \"side content\"; on the parent, then set grid-area: side and grid-area: content on the matching children.",
"Check that every area name matches exactly. Avoid making the sidebar too wide on small screens."),
"Responsive Design and the Viewport":(
"Responsive design makes a page work on different screen sizes. A visitor should be able to read the content on a phone without zooming or scrolling sideways.",
"Add the viewport meta element inside head. It tells the mobile browser to use the device's width as the page width. This does not create the layout by itself, but it gives responsive CSS the correct starting point.",
"Add the viewport meta element to your page. Open the page on a phone or use the browser's device preview. Compare how the page looks before and after adding the element.",
"Use <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\"> inside head.",
"Do not forget the viewport meta element. Then test the actual layout; the meta element alone does not make fixed-width content responsive."),
"Media Queries and Mobile-First CSS":(
"A media query applies CSS only when a condition is true. It lets you change a layout at different screen widths.",
"Mobile-first design starts with the layout for a small screen. Then use min-width media queries to add columns and wider spacing when more room is available. Choose a breakpoint when the content needs it, not only because a device has a certain name.",
"Make a card collection use one column on a phone. At a wider screen, make it two columns. At an even wider screen, make it three columns. Test just below and above each breakpoint.",
"Start with grid-template-columns: 1fr. Add @media (min-width: 700px) for two columns and @media (min-width: 1000px) for three columns.",
"Do not design only for a large screen. Check narrow widths and make sure there is no horizontal page scrolling."),
"Responsive Images and Fluid Layouts":(
"An image should fit its container without becoming stretched. A container should keep the page content at a comfortable width on large screens.",
"Use max-width: 100% so an image cannot grow wider than its parent. Use height: auto to keep the image's proportions. A centred container can use a percentage width and a maximum width. This gives the page room on small screens but stops lines from becoming too wide on large screens.",
"Add an image to your page and make it responsive. Wrap the main content in a container that has a maximum width. Test the page at phone and desktop sizes.",
"Use img { max-width: 100%; height: auto; } and a container with width: 90%; max-width: 1100px; margin: 0 auto.",
"Do not force an image to a fixed width larger than its parent. Do not set width and height in a way that stretches the image."),
"Build and Review a Responsive Website":(
"A finished website brings together page structure, content, navigation, CSS, and responsive layout. A project is not finished just because it looks good on one screen.",
"Build the HTML first. Add a title, header, navigation, main content, sections, and footer. Make sure links go to the correct page or section. Connect an external stylesheet. Add typography, spacing, and a layout. Finish by testing different widths and keyboard navigation.",
"Build a student portfolio with About, Projects, and Contact sections. Add navigation links that move to each section. Style it with CSS and make it work on a phone and desktop.",
"Use semantic HTML and matching section IDs. Use Flexbox or Grid for layout. Add a mobile-first media query. Test all links, images, text contrast, and keyboard focus.",
"Do not start with decoration. First make sure the content and links work. Test the narrow layout, fix horizontal overflow, and check the page with the keyboard.")
}
for mi in range(2,9):
    base=root/"modules"/f"module-{mi:02d}"
    mod=json.loads((base/"module.json").read_text())
    for li,item in enumerate(mod["lessons"],1):
        title=item["title"]
        if title not in notes: raise SystemExit("Missing teaching notes for "+title)
        intro,steps,task,solution,mistakes=notes[title]
        meta=json.loads((base/"lessons"/f"{li:02d}.json").read_text())
        code=meta["code_example"]
        lang=meta["code_language"]
        fence=chr(96)*3
        md=f"""# {title}

## What you will learn

{item['description']}

By the end of this lesson, you will know when to use this part of HTML or CSS and how to write a small working example.

## Lesson notes

{intro}

## Step by step

{steps}

## Worked example

{fence}{lang}
{code}
{fence}

## Read the example

Read the code from the first line. Find the element or selector named in the lesson. Look at the value or attribute beside it. Then find where the element closes or where the CSS rule ends. Try to say what each important line does before moving on.

## Practice

{task}

### Solution

{solution}

## Common mistakes

{mistakes}

## Check your understanding

1. Explain the main idea of this lesson in your own words.
2. Point to the line in the example that performs the main job.
3. What would you check first if the result did not appear?
4. Make one small change to the example and describe what changed.

## Key takeaways

- {intro}
- Use the correct HTML element or CSS property for the job.
- Save your work and check it in the browser.

## What's next?

Continue to the next lesson. Keep your example in the same practice project so that you can build on it.
"""
        (base/"lessons"/f"{li:02d}.md").write_text(md,encoding="utf-8")
        meta["description"]=item["description"]
        meta["learning_objectives"]=[item["description"],"Read and explain the worked example.","Complete the practice task and check the result."]
        meta["exercise"]={"type":"written","title":"Practice: "+title,"instructions":task,"expected_answer":solution}
        (base/"lessons"/f"{li:02d}.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n")
        questions=[
        {"type":"multiple_choice","prompt":"Which statement best describes the topic in this lesson?","options":[item["description"],"It is used only to change the browser tab.","It replaces all other HTML and CSS elements.","It is not used when building a website."],"answer":item["description"],"explanation":intro,"hint":"Think about the real job this element or CSS rule performs.","points":1},
        {"type":"multiple_choice","prompt":"Which approach should you follow when writing this code?","options":["Follow the steps and keep the elements or rules in the correct place.","Put the code anywhere in the document.","Remove the opening and closing structure.","Change many unrelated things at once."],"answer":"Follow the steps and keep the elements or rules in the correct place.","explanation":steps,"hint":"Look at the order and the parent element in the example.","points":1},
        {"type":"multiple_choice","prompt":"What is a useful first check when the example does not work?","options":["Check spelling, matching names, syntax, and file paths.","Delete the whole project.","Ignore the browser and continue.","Add unrelated code."],"answer":"Check spelling, matching names, syntax, and file paths.","explanation":mistakes,"hint":"Start by checking the exact characters you typed.","points":1},
        {"type":"multiple_choice","prompt":"How should you test your work?","options":["Save the file and check the result in a browser at more than one screen size when relevant.","Assume the code works because it looks familiar.","Only read the file name.","Do not refresh the browser."],"answer":"Save the file and check the result in a browser at more than one screen size when relevant.","explanation":"A browser check shows the result. Testing more than one width helps find layout problems early.","hint":"Think about where the visitor sees the result.","points":1},
        {"type":"multiple_choice","prompt":"What shows that you understand this lesson?","options":["You can make the example with your own content and explain the result.","You can repeat the title from memory.","You copied the example without testing it.","You skipped the practice."],"answer":"You can make the example with your own content and explain the result.","explanation":"Independent practice is stronger evidence of understanding than copying.","hint":"Choose the option that requires you to use the skill yourself.","points":1}
        ]
        (base/"questions"/f"lesson-{li:02d}.json").write_text(json.dumps({"lesson_slug":meta["slug"],"questions":questions},ensure_ascii=False,indent=2)+"\n")
        ex=[{"title":"Worked example","explanation":steps,"code":code,"language":lang,"expected_output":"The browser shows or applies the result explained in the lesson."} for _ in range(5)]
        (base/"examples"/f"lesson-{li:02d}.json").write_text(json.dumps({"lesson_slug":meta["slug"],"examples":ex},ensure_ascii=False,indent=2)+"\n")
    mod["description"]=mod["description"]
    (base/"module.json").write_text(json.dumps(mod,ensure_ascii=False,indent=2)+"\n")
print("Rewrote 28 HTML/CSS lessons with topic-specific teaching notes and practice.")
