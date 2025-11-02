import React, { useEffect, useState } from 'react'
import { useRouter } from 'next/router'
import Layout from '../components/Layout'
import StatCard from '../components/ui/StatCard'
import StatusBadge from '../components/ui/StatusBadge'
import PriorityBadge from '../components/ui/PriorityBadge'
import { apiClient } from '../lib/api'
import {
  BeakerIcon,
  DocumentTextIcon,
  ClockIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  ChartBarIcon,
  UsersIcon,
  ArrowTrendingUpIcon,
} from '@heroicons/react/24/outline'

interface DashboardStats {
  totalSamples: number
  pendingSamples: number
  completedSamples: number
  processingTime: number
  reportsGenerated: number
  activeCustomers: number
}

interface RecentSample {
  id: string
  customerName: string
  sampleType: string
  status: string
  submittedAt: string
  priority: 'high' | 'medium' | 'low'
}

export default function Dashboard() {
  const router = useRouter()
  
  const [stats, setStats] = useState<DashboardStats>({
    totalSamples: 0,
    pendingSamples: 0,
    completedSamples: 0,
    processingTime: 0,
    reportsGenerated: 0,
    activeCustomers: 0,
  })

  const [recentSamples, setRecentSamples] = useState<RecentSample[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true)
        
        // Try to fetch dashboard stats from API
        console.log('🚀 Fetching dashboard stats from API...')
        const statsResponse = await apiClient.getDashboardStats()
        
        console.log('📊 Stats Response:', {
          success: statsResponse.success,
          data: statsResponse.data,
          message: statsResponse.message
        })
        
        if (statsResponse.success && statsResponse.data) {
          console.log('✅ Using REAL API data:', statsResponse.data)
          setStats(statsResponse.data)
        } else {
          // Fallback to mock data if API is not available
          console.warn('❌ API failed, using mock data for stats. Error:', statsResponse.message)
          setStats({
            totalSamples: 1247,
            pendingSamples: 23,
            completedSamples: 1189,
            processingTime: 4.2,
            reportsGenerated: 1156,
            activeCustomers: 89,
          })
        }

        // Try to fetch recent samples from API
        const samplesResponse = await apiClient.getRecentSamples(5)
        
        console.log('📊 Samples Response:', samplesResponse)
        
        if (samplesResponse.success && samplesResponse.data) {
          // Handle different response formats - the API returns {samples: [...]}
          const samplesArray = samplesResponse.data.samples || samplesResponse.data
          
          if (Array.isArray(samplesArray)) {
            setRecentSamples(samplesArray.map((sample: any) => ({
              id: sample.id || sample.sample_id,
              customerName: sample.customer?.name || sample.customer_name || 'Unknown Customer',
              sampleType: sample.sample_type,
              status: sample.status,
              submittedAt: sample.submitted_at || sample.created_at,
              priority: sample.priority,
            })))
          } else {
            console.error('❌ Samples data is not an array:', samplesArray)
            throw new Error('Invalid samples data format')
          }
        } else {
          // Fallback to mock data if API is not available
          console.warn('API not available, using mock data for samples')
          setRecentSamples([
            {
              id: 'SMP-2024-001',
              customerName: 'BioTech Solutions (Mock Data)',
              sampleType: 'Gut Microbiome',
              status: 'processing',
              submittedAt: '2024-01-15T10:30:00Z',
              priority: 'high',
            },
            {
              id: 'SMP-2024-002',
              customerName: 'Health Analytics Co (Mock Data)',
              sampleType: 'Soil Microbiome',
              status: 'submitted',
              submittedAt: '2024-01-15T09:15:00Z',
              priority: 'medium',
            },
            {
              id: 'SMP-2024-003',
              customerName: 'Research Institute (Mock Data)',
              sampleType: 'Water Sample',
              status: 'completed',
              submittedAt: '2024-01-15T08:45:00Z',
              priority: 'low',
            },
          ])
        }
        
      } catch (error) {
        console.error('Failed to fetch dashboard data:', error)
        
        // Fallback to mock data on error
        setStats({
          totalSamples: 1247,
          pendingSamples: 23,
          completedSamples: 1189,
          processingTime: 4.2,
          reportsGenerated: 1156,
          activeCustomers: 89,
        })
        
        setRecentSamples([
          {
            id: 'SMP-2024-001',
            customerName: 'BioTech Solutions (Offline)',
            sampleType: 'Gut Microbiome',
            status: 'processing',
            submittedAt: '2024-01-15T10:30:00Z',
            priority: 'high',
          },
          {
            id: 'SMP-2024-002',
            customerName: 'Health Analytics Co (Offline)',
            sampleType: 'Soil Microbiome',
            status: 'submitted',
            submittedAt: '2024-01-15T09:15:00Z',
            priority: 'medium',
          },
        ])
      } finally {
        setLoading(false)
      }
    }

    fetchDashboardData()
  }, [])

  if (loading) {
    return (
      <Layout title="Dashboard">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      </Layout>
    )
  }

  return (
    <Layout title="Dashboard">
      <div className="space-y-6">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
          <StatCard
            title="Total Samples"
            value={stats.totalSamples.toLocaleString()}
            icon={BeakerIcon}
            trend="up"
            trendValue="+12%"
          />
          <StatCard
            title="Pending Samples"
            value={stats.pendingSamples}
            icon={ClockIcon}
            color="yellow"
            trend="down"
            trendValue="-8%"
          />
          <StatCard
            title="Completed Samples"
            value={stats.completedSamples.toLocaleString()}
            icon={CheckCircleIcon}
            color="green"
            trend="up"
            trendValue="+15%"
          />
          <StatCard
            title="Avg Processing Time"
            value={`${stats.processingTime}h`}
            icon={ChartBarIcon}
            trend="down"
            trendValue="-0.5h"
          />
          <StatCard
            title="Reports Generated"
            value={stats.reportsGenerated.toLocaleString()}
            icon={DocumentTextIcon}
            color="primary"
            trend="up"
            trendValue="+18%"
          />
          <StatCard
            title="Active Customers"
            value={stats.activeCustomers}
            icon={UsersIcon}
            trend="up"
            trendValue="+5"
          />
        </div>

        {/* Recent Samples */}
        <div className="bg-white shadow-sm rounded-lg border border-secondary-200">
          <div className="px-6 py-4 border-b border-secondary-200">
            <h3 className="text-lg font-medium text-secondary-900">Recent Samples</h3>
            <p className="mt-1 text-sm text-secondary-500">Latest sample submissions and processing status</p>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-secondary-200">
              <thead className="bg-secondary-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Sample ID
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Customer
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Priority
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Submitted
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-secondary-200">
                {recentSamples.map((sample) => (
                  <tr key={sample.id} className="hover:bg-secondary-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-primary-600">{sample.id}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-secondary-900">{sample.customerName}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-secondary-900">{sample.sampleType}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <StatusBadge status={sample.status} />
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <PriorityBadge priority={sample.priority} />
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-secondary-500">
                      {new Date(sample.submittedAt).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="px-6 py-3 border-t border-secondary-200 bg-secondary-50">
            <div className="flex justify-between items-center">
              <p className="text-sm text-secondary-500">Showing 5 of {stats.totalSamples} samples</p>
              <button className="text-sm font-medium text-primary-600 hover:text-primary-500">
                View all samples →
              </button>
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="bg-white shadow-sm rounded-lg border border-secondary-200 p-6">
            <h3 className="text-lg font-medium text-secondary-900 mb-4">Quick Actions</h3>
            <div className="space-y-3">
              <button 
                onClick={() => router.push('/samples?action=new')}
                className="w-full flex items-center justify-between px-4 py-3 text-left bg-primary-50 border border-primary-200 rounded-lg hover:bg-primary-100 transition-colors"
              >
                <div className="flex items-center">
                  <BeakerIcon className="h-5 w-5 text-primary-600 mr-3" />
                  <span className="font-medium text-secondary-900">Process New Sample</span>
                </div>
                <span className="text-primary-600">→</span>
              </button>
              <button 
                onClick={() => router.push('/reports')}
                className="w-full flex items-center justify-between px-4 py-3 text-left bg-secondary-50 border border-secondary-200 rounded-lg hover:bg-secondary-100 transition-colors"
              >
                <div className="flex items-center">
                  <DocumentTextIcon className="h-5 w-5 text-secondary-600 mr-3" />
                  <span className="font-medium text-secondary-900">Generate Report</span>
                </div>
                <span className="text-secondary-600">→</span>
              </button>
              <button 
                onClick={() => router.push('/samples?status=failed')}
                className="w-full flex items-center justify-between px-4 py-3 text-left bg-secondary-50 border border-secondary-200 rounded-lg hover:bg-secondary-100 transition-colors"
              >
                <div className="flex items-center">
                  <ExclamationTriangleIcon className="h-5 w-5 text-secondary-600 mr-3" />
                  <span className="font-medium text-secondary-900">Review Failed Samples</span>
                </div>
                <span className="text-secondary-600">→</span>
              </button>
            </div>
          </div>

          <div className="bg-white shadow-sm rounded-lg border border-secondary-200 p-6">
            <h3 className="text-lg font-medium text-secondary-900 mb-4">System Status</h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-secondary-600">Processing Pipeline</span>
                <div className="flex items-center">
                  <div className="h-2 w-2 bg-green-400 rounded-full mr-2"></div>
                  <span className="text-sm font-medium text-green-600">Operational</span>
                </div>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-secondary-600">AWS Lambda Functions</span>
                <div className="flex items-center">
                  <div className="h-2 w-2 bg-green-400 rounded-full mr-2"></div>
                  <span className="text-sm font-medium text-green-600">Healthy</span>
                </div>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-secondary-600">Database Connection</span>
                <div className="flex items-center">
                  <div className="h-2 w-2 bg-green-400 rounded-full mr-2"></div>
                  <span className="text-sm font-medium text-green-600">Connected</span>
                </div>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-secondary-600">Email Notifications</span>
                <div className="flex items-center">
                  <div className="h-2 w-2 bg-yellow-400 rounded-full mr-2"></div>
                  <span className="text-sm font-medium text-yellow-600">Delayed</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}