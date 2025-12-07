/**
 * Content Personalization Engine for Physical AI Textbook
 * Adapts content based on user profile, progress, and preferences
 */

class ContentPersonalizer {
  constructor(userProfile, userProgress) {
    this.userProfile = userProfile;
    this.userProgress = userProgress;
    this.learningStyle = this.determineLearningStyle();
    this.pace = this.determinePace();
  }

  determineLearningStyle() {
    // Analyze user interactions to determine learning style
    const interactions = this.userProfile.interactions || [];

    let visualCount = 0;
    let textualCount = 0;
    let practicalCount = 0;

    interactions.forEach(interaction => {
      if (interaction.type === 'diagram_click' || interaction.type === 'video_watch') {
        visualCount++;
      } else if (interaction.type === 'code_run' || interaction.type === 'exercise_complete') {
        practicalCount++;
      } else {
        textualCount++;
      }
    });

    const max = Math.max(visualCount, textualCount, practicalCount);

    if (max === visualCount) return 'visual';
    if (max === practicalCount) return 'practical';
    return 'textual';
  }

  determinePace() {
    // Determine user learning pace based on progress
    const completedModules = this.userProgress.completedModules || [];
    const totalTime = this.userProgress.totalTimeSpent || 0;
    const avgTimePerModule = totalTime / Math.max(completedModules.length, 1);

    if (avgTimePerModule < 1800) return 'fast'; // Less than 30 minutes per module
    if (avgTimePerModule > 7200) return 'slow'; // More than 2 hours per module
    return 'moderate';
  }

  personalizeContent(content, moduleId) {
    const personalizedContent = { ...content };

    // Adjust content based on learning style
    switch (this.learningStyle) {
      case 'visual':
        personalizedContent.priorityElements = ['diagrams', 'videos', 'animations'];
        personalizedContent.additionalResources = this.getVisualResources(moduleId);
        break;
      case 'practical':
        personalizedContent.priorityElements = ['code_examples', 'exercises', 'projects'];
        personalizedContent.additionalResources = this.getPracticalResources(moduleId);
        break;
      case 'textual':
        personalizedContent.priorityElements = ['detailed_explanations', 'references', 'theory'];
        personalizedContent.additionalResources = this.getTextualResources(moduleId);
        break;
    }

    // Adjust difficulty based on pace and progress
    personalizedContent.difficulty = this.adjustDifficulty(moduleId);

    // Add personalized recommendations
    personalizedContent.recommendations = this.generateRecommendations(moduleId);

    return personalizedContent;
  }

  getVisualResources(moduleId) {
    const resources = {
      'module-1-ros2': [
        { type: 'video', title: 'ROS2 Node Communication Visualized', url: '/videos/ros2-nodes.mp4' },
        { type: 'diagram', title: 'ROS2 Architecture Overview', url: '/diagrams/ros2-architecture.svg' }
      ],
      'module-2-gazebo': [
        { type: 'simulation', title: 'Interactive Gazebo Demo', url: '/simulations/gazebo-demo.html' },
        { type: 'animation', title: 'Physics Engine Visualization', url: '/animations/physics-engine.gif' }
      ],
      'module-3-isaac': [
        { type: 'video', title: 'NVIDIA Isaac Perception Pipeline', url: '/videos/isaac-perception.mp4' },
        { type: 'diagram', title: 'Isaac Sim Interface Tour', url: '/diagrams/isaac-interface.svg' }
      ],
      'module-4-vla': [
        { type: 'animation', title: 'VLA Model Architecture', url: '/animations/vla-architecture.gif' },
        { type: 'interactive', title: 'VLA Demo Playground', url: '/demos/vla-playground.html' }
      ]
    };

    return resources[moduleId] || [];
  }

  getPracticalResources(moduleId) {
    const resources = {
      'module-1-ros2': [
        { type: 'exercise', title: 'Build Your First ROS2 Publisher', url: '/exercises/ros2-publisher.py' },
        { type: 'project', title: 'ROS2 Robot Control System', url: '/projects/ros2-robot-control.zip' }
      ],
      'module-2-gazebo': [
        { type: 'lab', title: 'Gazebo World Building Workshop', url: '/labs/gazebo-world-building.md' },
        { type: 'challenge', title: 'Physics Simulation Challenge', url: '/challenges/physics-simulation.md' }
      ],
      'module-3-isaac': [
        { type: 'tutorial', title: 'Hands-on Isaac Sim Navigation', url: '/tutorials/isaac-navigation.md' },
        { type: 'project', title: 'Autonomous Robot with Isaac', url: '/projects/isaac-autonomous-robot.zip' }
      ],
      'module-4-vla': [
        { type: 'code_lab', title: 'Build a VLA Agent', url: '/code-labs/vla-agent.py' },
        { type: 'hackathon', title: 'VLA Integration Challenge', url: '/hackathons/vla-integration.md' }
      ]
    };

    return resources[moduleId] || [];
  }

  getTextualResources(moduleId) {
    const resources = {
      'module-1-ros2': [
        { type: 'paper', title: 'ROS2 Design Principles Deep Dive', url: '/papers/ros2-design-principles.pdf' },
        { type: 'reference', title: 'ROS2 API Documentation', url: '/docs/ros2-api-reference.pdf' }
      ],
      'module-2-gazebo': [
        { type: 'guide', title: 'Advanced Gazebo Plugin Development', url: '/guides/gazebo-plugins.md' },
        { type: 'research', title: 'Physics Simulation Research Papers', url: '/research/physics-simulation-papers.pdf' }
      ],
      'module-3-isaac': [
        { type: 'documentation', title: 'Isaac SDK Complete Reference', url: '/docs/isaac-sdk-reference.pdf' },
        { type: 'whitepaper', title: 'NVIDIA Isaac Technology Overview', url: '/whitepapers/isaac-technology.pdf' }
      ],
      'module-4-vla': [
        { type: 'research', title: 'VLA Model Architectures Survey', url: '/research/vla-architectures.pdf' },
        { type: 'specification', title: 'VLA Integration Guidelines', url: '/specs/vla-integration.pdf' }
      ]
    };

    return resources[moduleId] || [];
  }

  adjustDifficulty(moduleId) {
    const baseDifficulty = this.getBaseDifficulty(moduleId);
    const userSkill = this.userProfile.skillLevel || 'intermediate';

    // Adjust based on user skill and progress
    if (userSkill === 'beginner' && baseDifficulty > 3) {
      return Math.max(1, baseDifficulty - 1);
    } else if (userSkill === 'advanced' && baseDifficulty < 4) {
      return Math.min(5, baseDifficulty + 1);
    }

    return baseDifficulty;
  }

  getBaseDifficulty(moduleId) {
    const difficulties = {
      'intro': 1,
      'module-1-ros2': 2,
      'module-2-gazebo': 3,
      'module-3-isaac': 4,
      'module-4-vla': 5,
      'capstone': 4
    };

    return difficulties[moduleId] || 3;
  }

  generateRecommendations(moduleId) {
    const recommendations = [];

    // Based on learning style
    if (this.learningStyle === 'visual') {
      recommendations.push({
        type: 'tip',
        message: 'Try watching the video demonstrations first before reading the text.'
      });
    } else if (this.learningStyle === 'practical') {
      recommendations.push({
        type: 'tip',
        message: 'Focus on the code examples and try implementing them yourself.'
      });
    }

    // Based on pace
    if (this.pace === 'fast') {
      recommendations.push({
        type: 'speed',
        message: 'You\'re progressing quickly! Consider the advanced exercises for extra challenge.'
      });
    } else if (this.pace === 'slow') {
      recommendations.push({
        type: 'pace',
        message: 'Take your time with complex concepts. Additional resources are available.'
      });
    }

    // Module-specific recommendations
    const moduleRecommendations = this.getModuleRecommendations(moduleId);
    recommendations.push(...moduleRecommendations);

    return recommendations;
  }

  getModuleRecommendations(moduleId) {
    const recommendations = {
      'module-1-ros2': [
        {
          type: 'prerequisite',
          message: 'Make sure you understand basic Python programming before starting ROS2.'
        },
        {
          type: 'practice',
          message: 'Practice creating multiple ROS2 nodes that communicate with each other.'
        }
      ],
      'module-2-gazebo': [
        {
          type: 'hardware',
          message: 'Consider getting a good GPU for smooth Gazebo simulations.'
        },
        {
          type: 'practice',
          message: 'Experiment with different physics parameters in your simulations.'
        }
      ],
      'module-3-isaac': [
        {
          type: 'setup',
          message: 'Ensure you have NVIDIA GPU and drivers installed for Isaac Sim.'
        },
        {
          type: 'exploration',
          message: 'Try different sensor configurations in Isaac for various robotics tasks.'
        }
      ],
      'module-4-vla': [
        {
          type: 'foundation',
          message: 'Review computer vision and NLP concepts before diving into VLA.'
        },
        {
          type: 'innovation',
          message: 'Think about novel applications of VLA in robotics beyond the examples.'
        }
      ]
    };

    return recommendations[moduleId] || [];
  }
}

module.exports = ContentPersonalizer;
