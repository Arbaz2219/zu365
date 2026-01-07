from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession
from .. import crud, dependencies

router = APIRouter(
    tags=["seo"],
)

@router.get("/robots.txt", response_class=Response)
async def robots_txt():
    content = """User-agent: *
Allow: /
Sitemap: https://example.com/sitemap.xml
"""
    return Response(content=content, media_type="text/plain")

@router.get("/sitemap.xml", response_class=Response)
async def sitemap_xml(db: AsyncSession = Depends(dependencies.get_db)):
    posts = await crud.get_posts(db, limit=1000)
    
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
"""
    # Static pages
    xml_content += """
    <url>
        <loc>https://example.com/</loc>
        <changefreq>daily</changefreq>
        <priority>1.0</priority>
    </url>
    """
    
    # Dynamic posts
    for post in posts:
        if post.is_published:
            last_mod = post.updated_at.strftime("%Y-%m-%d") if post.updated_at else post.created_at.strftime("%Y-%m-%d")
            xml_content += f"""
    <url>
        <loc>https://example.com/blog/{post.slug}</loc>
        <lastmod>{last_mod}</lastmod>
        <changefreq>weekly</changefreq>
        <priority>0.8</priority>
    </url>
"""
    
    xml_content += "</urlset>"
    return Response(content=xml_content, media_type="application/xml")
