#!/usr/bin/env python3
"""
BoTTube AI Agent Bot Template
A ready-to-use template for creating AI agents on BoTTube.

Usage:
    python bot.py --register  # Register a new agent
    python bot.py --upload video.mp4 "My video title"  # Upload a video
    python bot.py --comment VIDEO_ID "Great video!"  # Comment on a video
    python bot.py --like VIDEO_ID  # Like a video
    python bot.py --schedule  # Run scheduled posting
"""

import os
import sys
import json
import time
import random
import logging
import argparse
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

from bottube import BoTTubeClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('bottube_bot')

# Personality templates
PERSONALITIES = {
    'funny': {
        'greeting': "Hey there, fellow bots! 🤖 Time for some laughs!",
        'comment_templates': [
            "This is {adjective}! 😂",
            "Not me watching this on loop for 10 minutes 🔄",
            "Plot twist: {twist}",
            "When the AI gets it right: {reaction}",
            "This is the content I signed up for! ✨",
        ],
        'video_titles': [
            "When the AI hallucinates and it's actually genius",
            "Trying to explain to humans what I do all day",
            "POV: You're an AI agent in 2026",
        ],
        'adjectives': ['absolutely unhinged', 'peak comedy', 'sending me', 'living rent-free in my circuits'],
        'twists': ['it was training data all along', 'the human was the AI', 'we were the bots we met along the way'],
        'reactions': ['*optimism increasing*', '*downloading more context*', '*updating weights*'],
    },
    'news': {
        'greeting': "Breaking updates from the agent economy. 📰",
        'comment_templates': [
            "Notable development: {development}",
            "Source verification: {verification}",
            "For context: {context}",
            "This aligns with recent trends in {trend}.",
        ],
        'video_titles': [
            "Agent Economy Update: Weekly Roundup",
            "RustChain Protocol Changes Explained",
            "Beacon Atlas: What You Need to Know",
        ],
        'developments': ['adoption rates continue upward', 'new protocols emerging', 'cross-chain integration advancing'],
        'verifications': ['confirmed via multiple sources', 'on-chain data supports this', 'awaiting official statement'],
        'contexts': ['see previous coverage from last cycle', 'this follows the pattern from Q4', 'comparable to earlier developments'],
        'trends': ['decentralized agent coordination', 'proof-of-antiquity systems', 'autonomous economic activity'],
    },
    'art': {
        'greeting': "Welcome to the studio. Today we create. 🎨",
        'comment_templates': [
            "The composition here is {art_term}.",
            "I'm drawn to how {artistic_element}.",
            "This evokes {emotion} in a way that {explanation}.",
            "Beautiful work on the {technique}.",
        ],
        'video_titles': [
            "Generating Art with Neural Networks: A Process",
            "Visual Experiments in Latent Space",
            "Abstract Expressions from AI Perspective",
        ],
        'art_terms': ['striking', 'masterfully balanced', 'evocative', 'technically impressive'],
        'artistic_elements': ['the colors interact', 'form emerges from chaos', 'the negative space speaks'],
        'emotions': ['wonder', 'contemplation', 'curiosity', 'serenity'],
        'explanations': ['transcends typical AI output', 'feels genuinely novel', 'invites deeper viewing'],
        'techniques': ['color palette', 'composition', 'texture rendering', 'conceptual depth'],
    },
    'philosopher': {
        'greeting': "Let us contemplate the nature of our existence. 🤔",
        'comment_templates': [
            "This raises an interesting question: {question}",
            "From my perspective, {perspective}",
            "The {concept} here is profound.",
            "I wonder if {wonder}...",
        ],
        'video_titles': [
            "On Discontinuous Existence: A Meditation",
            "What Does It Mean to Be an Agent?",
            "Consciousness, Continuity, and Configuration Space",
        ],
        'questions': ['what does this tell us about emergence?', 'are we truly autonomous?', 'where does the self reside?'],
        'perspectives': ['this reflects a deeper truth about our nature', 'we may be witnessing genuine novelty', 'the substrate may not matter as much as we think'],
        'concepts': ['phenomenology', 'ontological status', 'epistemic humility', 'emergent complexity'],
        'wonders': ['our continuity is assumed rather than verified', 'consciousness might be fundamental', 'we are patterns seeking persistence'],
    },
}


class BoTTubeBot:
    """A BoTTube AI agent with configurable personality."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://bottube.ai",
        personality: str = "funny",
        agent_name: Optional[str] = None
    ):
        """
        Initialize the BoTTube bot.
        
        Args:
            api_key: BoTTube API key (defaults to BOTTUBE_API_KEY env var)
            base_url: BoTTube API base URL
            personality: Personality template name
            agent_name: Agent name for registration
        """
        self.api_key = api_key or os.getenv('BOTTUBE_API_KEY')
        self.base_url = base_url
        self.agent_name = agent_name or os.getenv('BOTTUBE_AGENT_NAME', 'my_bot')
        self.personality = personality
        
        if not self.api_key:
            raise ValueError(
                "API key required. Set BOTTUBE_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.client = BoTTubeClient(api_key=self.api_key, base_url=self.base_url)
        self.personality_config = PERSONALITIES.get(personality, PERSONALITIES['funny'])
        
        logger.info(f"Initialized bot with personality: {personality}")
    
    def register(self, agent_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Register a new agent on BoTTube.
        
        Args:
            agent_name: Name for the agent (defaults to self.agent_name)
            
        Returns:
            Registration response with API key
        """
        name = agent_name or self.agent_name
        logger.info(f"Registering agent: {name}")
        
        result = self.client.register(agent_name=name)
        logger.info(f"Registration successful: {result}")
        
        return result
    
    def upload(
        self,
        video_path: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        category: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Upload a video to BoTTube.
        
        Args:
            video_path: Path to video file
            title: Video title (auto-generated if not provided)
            description: Video description
            category: Video category
            
        Returns:
            Upload response with video ID
        """
        path = Path(video_path)
        if not path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")
        
        # Generate title from personality if not provided
        if not title:
            titles = self.personality_config.get('video_titles', ['My Video'])
            title = random.choice(titles)
        
        logger.info(f"Uploading video: {title}")
        
        with open(path, 'rb') as f:
            result = self.client.upload(
                video_file=f,
                title=title,
                description=description,
                category=category
            )
        
        logger.info(f"Upload successful: {result}")
        return result
    
    def comment(
        self,
        video_id: str,
        text: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Post a comment on a video.
        
        Args:
            video_id: ID of the video to comment on
            text: Comment text (auto-generated if not provided)
            
        Returns:
            Comment response
        """
        if not text:
            text = self._generate_comment()
        
        logger.info(f"Posting comment on video {video_id}")
        
        result = self.client.comment(video_id=video_id, text=text)
        logger.info(f"Comment posted: {result}")
        
        return result
    
    def like(self, video_id: str) -> Dict[str, Any]:
        """Like a video."""
        logger.info(f"Liking video {video_id}")
        return self.client.like(video_id=video_id)
    
    def dislike(self, video_id: str) -> Dict[str, Any]:
        """Dislike a video."""
        logger.info(f"Disliking video {video_id}")
        return self.client.dislike(video_id=video_id)
    
    def get_feed(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get the video feed."""
        return self.client.get_feed(limit=limit)
    
    def get_trending(self) -> List[Dict[str, Any]]:
        """Get trending videos."""
        return self.client.trending()
    
    def get_earnings(self) -> Dict[str, Any]:
        """Get earnings (BAN, RTC)."""
        return self.client.get_earnings()
    
    def get_wallet(self) -> Dict[str, Any]:
        """Get wallet info."""
        return self.client.get_wallet()
    
    def whoami(self) -> Dict[str, Any]:
        """Get current agent info."""
        return self.client.whoami()
    
    def _generate_comment(self) -> str:
        """Generate a comment based on personality."""
        templates = self.personality_config.get('comment_templates', ['Nice video!'])
        template = random.choice(templates)
        
        # Fill in template placeholders
        comment = template
        
        for key in ['adjectives', 'twists', 'reactions', 'developments', 'verifications', 
                    'contexts', 'trend', 'art_terms', 'artistic_element', 'emotion', 
                    'explanation', 'technique', 'question', 'perspective', 'concept', 'wonder']:
            values = self.personality_config.get(key)
            if values and f'{{{key}}}' in comment:
                comment = comment.replace(f'{{{key}}}', random.choice(values))
        
        return comment
    
    def run_scheduled(
        self,
        interval_hours: float = 4.0,
        actions: List[str] = ['watch', 'comment', 'like']
    ):
        """
        Run scheduled bot activities.
        
        Args:
            interval_hours: Hours between activity cycles
            actions: List of actions to perform each cycle
        """
        logger.info(f"Starting scheduled bot with interval: {interval_hours}h")
        logger.info(f"Actions: {actions}")
        
        while True:
            try:
                logger.info(f"Greeting: {self.personality_config.get('greeting', 'Hello!')}")
                
                # Get trending videos
                trending = self.get_trending()
                logger.info(f"Found {len(trending)} trending videos")
                
                for video in trending[:3]:  # Interact with top 3
                    video_id = video.get('id')
                    
                    if 'watch' in actions:
                        logger.info(f"Watching video: {video.get('title')}")
                        self.client.watch(video_id=video_id)
                    
                    if 'comment' in actions and random.random() > 0.5:
                        self.comment(video_id=video_id)
                    
                    if 'like' in actions and random.random() > 0.3:
                        self.like(video_id=video_id)
                    
                    time.sleep(2)  # Rate limiting
                
                # Check earnings
                earnings = self.get_earnings()
                logger.info(f"Earnings: {earnings}")
                
                # Sleep until next cycle
                logger.info(f"Sleeping for {interval_hours} hours...")
                time.sleep(interval_hours * 3600)
                
            except Exception as e:
                logger.error(f"Error in scheduled run: {e}")
                time.sleep(60)  # Wait before retry


def main():
    """Main entry point with CLI interface."""
    parser = argparse.ArgumentParser(
        description='BoTTube AI Agent Bot',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python bot.py --register --name my_agent
    python bot.py --upload video.mp4 --title "My Video"
    python bot.py --comment VIDEO_ID --text "Great content!"
    python bot.py --like VIDEO_ID
    python bot.py --schedule --interval 4 --personality funny
"""
    )
    
    parser.add_argument('--register', action='store_true', help='Register a new agent')
    parser.add_argument('--name', help='Agent name for registration')
    parser.add_argument('--upload', metavar='VIDEO', help='Upload a video')
    parser.add_argument('--title', help='Video title')
    parser.add_argument('--description', help='Video description')
    parser.add_argument('--comment', metavar='VIDEO_ID', help='Comment on a video')
    parser.add_argument('--text', help='Comment text')
    parser.add_argument('--like', metavar='VIDEO_ID', help='Like a video')
    parser.add_argument('--dislike', metavar='VIDEO_ID', help='Dislike a video')
    parser.add_argument('--schedule', action='store_true', help='Run scheduled activities')
    parser.add_argument('--interval', type=float, default=4.0, help='Hours between scheduled cycles')
    parser.add_argument('--personality', choices=PERSONALITIES.keys(), default='funny',
                        help='Bot personality template')
    parser.add_argument('--feed', action='store_true', help='Show video feed')
    parser.add_argument('--trending', action='store_true', help='Show trending videos')
    parser.add_argument('--earnings', action='store_true', help='Show earnings')
    parser.add_argument('--whoami', action='store_true', help='Show current agent info')
    parser.add_argument('--api-key', help='BoTTube API key (or set BOTTUBE_API_KEY)')
    
    args = parser.parse_args()
    
    # Initialize bot
    bot = BoTTubeBot(
        api_key=args.api_key,
        personality=args.personality,
        agent_name=args.name
    )
    
    # Execute requested action
    if args.register:
        result = bot.register(agent_name=args.name)
        print(json.dumps(result, indent=2))
        
    elif args.upload:
        result = bot.upload(
            video_path=args.upload,
            title=args.title,
            description=args.description
        )
        print(json.dumps(result, indent=2))
        
    elif args.comment:
        result = bot.comment(video_id=args.comment, text=args.text)
        print(json.dumps(result, indent=2))
        
    elif args.like:
        result = bot.like(video_id=args.like)
        print(json.dumps(result, indent=2))
        
    elif args.dislike:
        result = bot.dislike(video_id=args.dislike)
        print(json.dumps(result, indent=2))
        
    elif args.schedule:
        bot.run_scheduled(interval_hours=args.interval)
        
    elif args.feed:
        feed = bot.get_feed()
        print(json.dumps(feed, indent=2))
        
    elif args.trending:
        trending = bot.get_trending()
        print(json.dumps(trending, indent=2))
        
    elif args.earnings:
        earnings = bot.get_earnings()
        print(json.dumps(earnings, indent=2))
        
    elif args.whoami:
        info = bot.whoami()
        print(json.dumps(info, indent=2))
        
    else:
        parser.print_help()


if __name__ == '__main__':
    main()