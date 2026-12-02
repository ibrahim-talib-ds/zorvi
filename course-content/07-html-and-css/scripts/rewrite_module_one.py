import json
from pathlib import Path
root=Path("/home/ibrahim/Projects/zorvi/course-content/07-html-and-css")
items=[
{
"title":"Create Your First HTML File","description":"Create a folder, make an HTML file, and open it in a browser.","language":"html",
"code":"<!doctype html>\n<html>\n</html>",
"teaching":"""Before writing a website, you need a place to save it. A website can contain many files, but today we will make only one.

1. Create a folder on your computer. Name it my-first-website.
2. Open your code editor.
3. Open the folder you just created.
4. Create a new file named index.html.

The name index.html is common for a website's first page. The ending .html tells the computer that this file contains HTML.

Now type the two lines in the example. Save the file. Open index.html in your browser. You will see a blank page. That is correct. We have made an HTML document, but we have not put any visible words on it yet.

HTML is written with tags. A tag is written between angle brackets. The first line is a special instruction for the browser. The second line starts the HTML document. The last line closes it.""",
"walk":"The first line is written before the html element. The opening html tag is followed by the closing html tag. The closing tag has a slash. Everything we add to this page will go between those two html tags.",
"task":"Create the my-first-website folder and index.html file. Type the example, save it, and open it in your browser. Then add an empty line between the html tags and save again.",
"solution":"Your file should be named index.html and contain the doctype line followed by an opening html tag and a closing html tag. The browser should open the file without displaying an error.",
"mistakes":"Make sure the file is named index.html, not index.html.txt. Save the file before opening it. If the browser displays the code as words, check the file extension."
},
{
"title":"The DOCTYPE and HTML Element","description":"Understand the doctype instruction and the html element that contains the whole page.","language":"html",
"code":"<!doctype html>\n<html lang=\"en\">\n</html>",
"teaching":"""Look at the first line: <!doctype html>. This is called the doctype declaration. It tells the browser that this page uses modern HTML. Write it once, at the very top of the file. It is not a normal HTML element, so it does not need a closing tag.

The next line is <html lang="en">. This is the opening html tag. The html element is the outside container for the whole page. All the page's HTML elements will be written inside it.

The last line is </html>. This is the closing html tag. The forward slash means that the element is finished.

You can see one new detail: lang="en". This is an attribute. An attribute gives extra information about an element. Here, lang tells the browser the language of the page. Use en for English. For a Tajik-language page, use tg.""",
"walk":"Read the example from top to bottom. First the browser sees the doctype. Then the html element starts. The lang attribute says the page language is English. At the bottom, the html element closes. The opening and closing tags make a container.",
"task":"Add the doctype and html element to your file. Set the language to English. Then change en to tg and save. Change it back to en when you finish.",
"solution":"The first line is <!doctype html>. The next line is <html lang=\"en\">. The final line is </html>. The language value can be changed to tg for Tajik.",
"mistakes":"Do not put the doctype after the html opening tag. Do not write a closing doctype. Do not forget the slash in </html>. Keep all page elements between the opening and closing html tags."
},
{
"title":"The HEAD and TITLE Elements","description":"Add the head section and give your page a name in the browser tab.","language":"html",
"code":"<!doctype html>\n<html lang=\"en\">\n<head>\n  <title>My First Website</title>\n</head>\n</html>",
"teaching":"""Our page now has an outside container. Next, we will add information about the page.

Inside html, write <head>. The head element contains information that the browser needs about the page. Much of this information is not displayed as text in the page itself.

Inside head, write <title>. The title gives the page its name. You can see this name in the browser tab at the top of the window.

For example, if the title says My First Website, the browser tab will show My First Website. If you change the title to About Me and refresh the page, the tab will show About Me.

Notice where the title is written: it is inside head. Do not put your visible page heading here. We will add visible words in the body in the next lesson.""",
"walk":"The head element starts after the html opening tag. The title element is inside head. The words My First Website are the title's text. Then title closes, followed by head. Indentation helps us see that title belongs inside head.",
"task":"Add head and title to your file. Set the title text to My First HTML Page. Save and look at the browser tab. Change the title to About Me and refresh.",
"solution":"The head element must be inside html. The title element must be inside head. The browser tab should show the text between the title tags.",
"mistakes":"Do not put title outside head. Do not confuse the browser tab title with a heading that visitors read inside the page. Do not forget the closing title and head tags."
},
{
"title":"The BODY Element: Show Words on the Page","description":"Add the body element and write your first visible heading and paragraph.","language":"html",
"code":"<!doctype html>\n<html lang=\"en\">\n<head>\n  <title>My First Website</title>\n</head>\n<body>\n  <h1>Hello! I am learning HTML.</h1>\n  <p>This is my first web page.</p>\n</body>\n</html>",
"teaching":"""We have given the page a name, but it still has no visible content. The body element is where we put the words and other content that visitors see.

Write <body> after the closing head tag. At the bottom of the body content, write </body>. The body belongs inside html, just like head.

Inside body, we have written two new elements. The h1 element creates the main heading on the page. The p element creates a paragraph. The words between the opening and closing tags are displayed by the browser.

This is the first time our page has visible content. Save the file and refresh the browser. You should see a large heading and a paragraph underneath it.

Remember the difference:
- title is inside head and appears in the browser tab.
- h1 is inside body and appears as the main heading on the page.
- p is inside body and displays a paragraph.""",
"walk":"The browser reads the document from top to bottom. It finds head and reads the page title. Then it finds body and displays the h1 and p content. The closing body tag marks the end of the visible page content. The closing html tag ends the whole document.",
"task":"Change the h1 text to your name. Change the paragraph to one sentence about yourself. Save the file and refresh the browser. Then change only the paragraph and refresh again.",
"solution":"Your browser should show your name as the main heading and your sentence underneath it. The title in the browser tab should remain My First Website unless you also change the title element.",
"mistakes":"Put h1 and p inside body, not inside head. Make sure body is inside html. Every opening h1 and p tag must have a matching closing tag."
}
]
base=root/"modules"/"module-01"
mod=json.loads((base/"module.json").read_text())
mod["title"]="Your First HTML Page"
mod["description"]="Start from an empty file. Learn the basic document parts in the right order."
mod["learning_outcomes"]=["Create and open an HTML file.","Explain the doctype, html, head, title, and body parts.","Add a visible heading and paragraph to a web page."]
for i,item in enumerate(items,1):
    stem=f"{i:02d}"
    slug=f"{i:02d}-"+item["title"].lower().replace(" ","-").replace(":","")
    fence=chr(96)*3
    md=f"""# {item['title']}

## What you will learn

{item['description']}

By the end, you should be able to make this part yourself and explain what it does.

## Lesson

{item['teaching']}

## Example

{fence}{item['language']}
{item['code']}
{fence}

## Read the example

{item['walk']}

## Your turn

{item['task']}

## Solution

{item['solution']}

## Common mistakes

{item['mistakes']}

## Remember

- Type the example yourself.
- Save the file before checking it.
- Open or refresh the page in your browser.
- Change one thing at a time so you can see what changed.

## What's next?

In the next lesson, we will add the next part of the page. Keep this file; we will continue building it instead of starting again.
"""
    (base/"lessons"/f"{stem}.md").write_text(md,encoding="utf-8")
    meta={"lesson_number":i,"slug":slug,"title":item["title"],"description":item["description"],"duration_minutes":20 if i<4 else 25,"free_preview_candidate":i==1,"learning_objectives":[item["description"],"Read the code example and explain its parts.","Complete the task and check it in a browser."],"practice_questions_target":5,"code_language":item["language"],"code_example":item["code"],"exercise":{"type":"written","title":"Practice: "+item["title"],"instructions":item["task"],"expected_answer":item["solution"]}}
    (base/"lessons"/f"{stem}.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n")
    qs=[
    {"type":"multiple_choice","prompt":"Which statement is correct?","options":[item["description"],"This part is only used to decorate a page.","This part replaces the browser.","This part is not used in an HTML document."],"answer":item["description"],"explanation":item["teaching"],"hint":"Think about the job this lesson teaches.","points":1},
    {"type":"multiple_choice","prompt":"Where should you put the code taught in this lesson?","options":["Follow the location shown in the lesson example.","Put every tag at the top before the doctype.","Put all HTML inside the title element.","Put all content after the closing html tag."],"answer":"Follow the location shown in the lesson example.","explanation":item["walk"],"hint":"Look at which element contains the new part.","points":1},
    {"type":"multiple_choice","prompt":"What should you do after editing the HTML file?","options":["Save it and refresh the browser.","Close the editor without saving.","Rename it to a text file.","Delete the opening tags."],"answer":"Save it and refresh the browser.","explanation":"The browser displays the saved file. Refresh to see your latest changes.","hint":"The browser needs to load the updated file.","points":1},
    {"type":"multiple_choice","prompt":"Which is a useful first check when the page does not look right?","options":["Check spelling, tag order, and matching opening and closing tags.","Add random tags until the page changes.","Remove the doctype.","Ignore the result."],"answer":"Check spelling, tag order, and matching opening and closing tags.","explanation":item["mistakes"],"hint":"Check the exact code you typed.","points":1},
    {"type":"multiple_choice","prompt":"How can you check that you understand this lesson?","options":["Make the example with your own text and explain what each new part does.","Memorise the example without opening it.","Skip the practice task.","Copy code from another website without reading it."],"answer":"Make the example with your own text and explain what each new part does.","explanation":"You understand the idea when you can use it yourself and explain the result.","hint":"Choose the action that shows independent understanding.","points":1}
    ]
    (base/"questions"/f"lesson-{i:02d}.json").write_text(json.dumps({"lesson_slug":slug,"questions":qs},ensure_ascii=False,indent=2)+"\n")
    ex=[{"title":"Step-by-step example","explanation":item["walk"],"code":item["code"],"language":item["language"],"expected_output":"The page contains the document part described in this lesson."} for _ in range(5)]
    (base/"examples"/f"lesson-{i:02d}.json").write_text(json.dumps({"lesson_slug":slug,"examples":ex},ensure_ascii=False,indent=2)+"\n")
    mod["lessons"][i-1].update({"lesson_number":i,"slug":slug,"title":item["title"],"description":item["description"],"duration_minutes":20 if i<4 else 25,"content_file":f"lessons/{stem}.md","metadata_file":f"lessons/{stem}.json","questions_file":f"questions/lesson-{i:02d}.json","examples_file":f"examples/lesson-{i:02d}.json"})
(base/"module.json").write_text(json.dumps(mod,ensure_ascii=False,indent=2)+"\n")
print("Rewrote Module 1 as four gradual lessons: file, DOCTYPE/html, head/title, body/h1/p.")
